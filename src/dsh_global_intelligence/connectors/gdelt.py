"""GDELT DOC 2.0 connector for public news discovery.

GDELT results are media leads, not independently verified facts.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ..models import Domain, EvidenceType, ResearchDocument, ResearchRequest, Source

API_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
SOURCE_ID = "gdelt-doc-api"


def gdelt_source() -> Source:
    return Source(
        source_id=SOURCE_ID,
        name="GDELT DOC 2.0",
        url=API_URL,
        publisher="The GDELT Project",
        source_type=EvidenceType.JOURNALISM,
        domains=(Domain.NEWS, Domain.INTERNATIONAL_EVENTS),
        notes=(
            "Indexes monitored online news coverage. Article inclusion is not a "
            "verification or endorsement of its claims."
        ),
    )


def _parse_seendate(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    except ValueError:
        return None


@dataclass(slots=True)
class GDELTNewsConnector:
    """Search recent monitored news using the public GDELT DOC API."""

    timespan: str = "7d"
    max_records: int = 50
    timeout: float = 20.0
    name: str = "GDELT DOC 2.0"
    domains: tuple[Domain, ...] = (Domain.NEWS, Domain.INTERNATIONAL_EVENTS)

    def __post_init__(self) -> None:
        if not 1 <= self.max_records <= 250:
            raise ValueError("max_records must be between 1 and 250")
        if self.timeout <= 0:
            raise ValueError("timeout must be positive")
        if not self.timespan.strip():
            raise ValueError("timespan cannot be empty")

    def build_query(self, request: ResearchRequest) -> str:
        terms = request.query.strip()
        if not terms:
            raise ValueError("query cannot be empty")
        filters = [terms]
        # GDELT accepts country names without spaces or two-character FIPS codes.
        # Do not silently pass ISO-3166 alpha-2 codes as if they were FIPS codes.
        for country in request.countries:
            normalized = "".join(country.strip().lower().split())
            if normalized:
                filters.append(f"sourcecountry:{normalized}")
        for language in request.languages:
            normalized = language.strip().lower()
            if normalized:
                filters.append(f"sourcelang:{normalized}")
        return " ".join(filters)

    def search(self, request: ResearchRequest) -> list[ResearchDocument]:
        if request.domains and not any(domain in self.domains for domain in request.domains):
            return []

        params = urlencode(
            {
                "query": self.build_query(request),
                "mode": "ArtList",
                "format": "json",
                "maxrecords": self.max_records,
                "timespan": self.timespan,
                "sort": "DateDesc",
            }
        )
        http_request = Request(
            f"{API_URL}?{params}",
            headers={
                "User-Agent": (
                    "DSH-Global-Intelligence/0.1 "
                    "(https://github.com/sususgh/DSH-Global-Intelligence)"
                )
            },
        )
        try:
            with urlopen(http_request, timeout=self.timeout) as response:
                payload = response.read().decode("utf-8")
        except HTTPError as exc:
            raise RuntimeError(f"GDELT returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"GDELT request failed: {exc}") from exc

        try:
            data = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"GDELT returned a non-JSON response: {payload[:200]}") from exc

        if not isinstance(data, dict):
            raise TypeError("GDELT response must be a JSON object")
        articles = data.get("articles", [])
        if not isinstance(articles, list):
            raise TypeError("GDELT response articles field must be a list")

        documents: list[ResearchDocument] = []
        for article in articles:
            if not isinstance(article, dict):
                continue
            url = str(article.get("url") or "").strip()
            title = str(article.get("title") or "").strip()
            if not url or not title:
                continue
            document_id = hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
            source_country = article.get("sourcecountry")
            documents.append(
                ResearchDocument(
                    document_id=f"gdelt-{document_id}",
                    title=title,
                    url=url,
                    source_id=SOURCE_ID,
                    domain=Domain.NEWS,
                    evidence_type=EvidenceType.JOURNALISM,
                    published_at=_parse_seendate(article.get("seendate")),
                    country_code=(
                        source_country.upper()
                        if isinstance(source_country, str) and len(source_country) == 2
                        else None
                    ),
                    language=article.get("language") or None,
                    metadata={
                        "publisher_domain": article.get("domain"),
                        "source_country": source_country,
                        "mobile_url": article.get("url_mobile"),
                        "image_url": article.get("socialimage"),
                        "aggregator": "GDELT DOC 2.0",
                    },
                )
            )
        return documents
