"""Official UN News RSS connector.

UN News is an official United Nations news service. Its reporting is an official
institutional publication, not an independent verification of every underlying claim.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from ..models import Domain, EvidenceType, ResearchDocument, ResearchRequest, Source

SOURCE_ID = "un-news-rss"
BASE_URL = "https://news.un.org/feed/subscribe/{language}/news/all/rss.xml"
LANGUAGES = {
    "en": "English",
    "fr": "French",
    "es": "Spanish",
    "ar": "Arabic",
    "ru": "Russian",
    "zh": "Chinese",
}


def un_news_source() -> Source:
    return Source(
        source_id=SOURCE_ID,
        name="UN News",
        url="https://news.un.org/",
        publisher="United Nations",
        source_type=EvidenceType.OFFICIAL_STATEMENT,
        domains=(Domain.NEWS, Domain.INTERNATIONAL_EVENTS, Domain.POLITICS),
        notes=(
            "Official United Nations news service. Treat items as UN institutional "
            "reporting and statements, not independent verification of all claims."
        ),
    )


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(element: ElementTree.Element, *names: str) -> str | None:
    wanted = {name.lower() for name in names}
    for child in element:
        if _local_name(child.tag) in wanted and child.text:
            return child.text.strip()
    return None


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def _entry_fields(entry: ElementTree.Element) -> tuple[str, str, str | None, str | None]:
    title = _child_text(entry, "title") or ""
    link = _child_text(entry, "link") or ""
    # Atom links commonly store href in an attribute rather than element text.
    if not link:
        for child in entry:
            if _local_name(child.tag) == "link":
                rel = child.attrib.get("rel", "alternate")
                if rel == "alternate" and child.attrib.get("href"):
                    link = child.attrib["href"].strip()
                    break
    published = _child_text(entry, "pubDate", "published", "updated", "date")
    summary = _child_text(entry, "description", "summary", "content", "encoded")
    return title, link, published, summary


@dataclass(slots=True)
class UNNewsRSSConnector:
    """Fetch and normalize UN News RSS feeds in the six UN official languages."""

    timeout: float = 20.0
    max_per_feed: int = 100
    name: str = "UN News RSS"
    domains: tuple[Domain, ...] = (
        Domain.NEWS, Domain.INTERNATIONAL_EVENTS, Domain.POLITICS
    )

    def __post_init__(self) -> None:
        if self.timeout <= 0:
            raise ValueError("timeout must be positive")
        if not 1 <= self.max_per_feed <= 500:
            raise ValueError("max_per_feed must be between 1 and 500")

    def _selected_languages(self, request: ResearchRequest) -> dict[str, str]:
        if not request.languages:
            return LANGUAGES
        wanted = {item.casefold().strip() for item in request.languages}
        return {
            code: name for code, name in LANGUAGES.items()
            if code in wanted or name.casefold() in wanted
        }

    def _fetch_feed(self, language: str) -> bytes:
        url = BASE_URL.format(language=language)
        request = Request(url, headers={"User-Agent": "DSH-Global-Intelligence/0.1"})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except HTTPError as exc:
            raise RuntimeError(f"UN News RSS returned HTTP {exc.code} ({language})") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"UN News RSS request failed ({language}): {exc}") from exc

    def search(self, request: ResearchRequest) -> list[ResearchDocument]:
        if request.domains and not any(domain in self.domains for domain in request.domains):
            return []
        # UN News feeds are global-language feeds, not country-specific feeds.
        if request.countries:
            return []
        query = request.query.casefold().strip()
        documents: list[ResearchDocument] = []
        for code, language_name in self._selected_languages(request).items():
            payload = self._fetch_feed(code)
            try:
                root = ElementTree.fromstring(payload)
            except ElementTree.ParseError as exc:
                raise RuntimeError(f"UN News RSS returned invalid XML ({code})") from exc
            entries = [
                node for node in root.iter()
                if _local_name(node.tag) in {"item", "entry"}
            ]
            for entry in entries[: self.max_per_feed]:
                title, url, published_text, summary = _entry_fields(entry)
                if not title or not url:
                    continue
                searchable = f"{title} {summary or ''}".casefold()
                if query and not all(term in searchable for term in query.split()):
                    continue
                digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
                documents.append(ResearchDocument(
                    document_id=f"unnews-{digest}",
                    title=title,
                    url=url,
                    source_id=SOURCE_ID,
                    domain=Domain.NEWS,
                    evidence_type=EvidenceType.OFFICIAL_STATEMENT,
                    published_at=_parse_date(published_text),
                    language=language_name,
                    metadata={
                        "publisher": "United Nations",
                        "feed_language": code,
                        "feed_url": BASE_URL.format(language=code),
                        "summary": summary,
                        "source_class": "official_institutional_news",
                        "country_filter_supported": False,
                    },
                ))
        return documents
