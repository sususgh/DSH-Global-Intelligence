"""Deterministic clustering of news documents into tentative event timelines."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime
from difflib import SequenceMatcher
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .models import ResearchDocument

_TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid"}
_STOP_WORDS = {"a", "an", "and", "are", "as", "at", "auf", "aus", "bei", "by", "das", "de", "der", "die", "ein", "eine", "for", "from", "in", "into", "is", "la", "le", "les", "mit", "of", "on", "or", "the", "to", "und", "von", "with", "zu"}


def canonicalize_url(url: str) -> str:
    """Remove fragments and common tracking parameters for URL deduplication."""
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    port = f":{parts.port}" if parts.port and parts.port not in (80, 443) else ""
    query = urlencode(sorted(
        (key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key.lower() not in _TRACKING_KEYS and not key.lower().startswith("utm_")
    ))
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), host + port, path, query, ""))


def _tokens(title: str) -> set[str]:
    return {token for token in re.findall(r"[^\W_]+", title.casefold(), flags=re.UNICODE)
            if len(token) > 1 and token not in _STOP_WORDS}


def _title_similarity(left: str, right: str) -> float:
    left_tokens, right_tokens = _tokens(left), _tokens(right)
    if not left_tokens or not right_tokens:
        return 0.0
    jaccard = len(left_tokens & right_tokens) / len(left_tokens | right_tokens)
    a, b = " ".join(sorted(left_tokens)), " ".join(sorted(right_tokens))
    return max(jaccard, SequenceMatcher(None, a, b).ratio())


@dataclass(slots=True)
class EventTimeline:
    """A tentative cluster of related reports, not a fact-checked event."""
    event_id: str
    title: str
    documents: list[ResearchDocument] = field(default_factory=list)
    countries: list[str] = field(default_factory=list)
    languages: list[str] = field(default_factory=list)
    first_published_at: datetime | None = None
    last_published_at: datetime | None = None

    @property
    def timeline(self) -> list[ResearchDocument]:
        """Documents in publication-time order; undated reports come last."""
        return sorted(self.documents, key=lambda doc: (
            doc.published_at is None, doc.published_at or datetime.max
        ))


def deduplicate_documents(documents: list[ResearchDocument]) -> list[ResearchDocument]:
    """Keep the first document for each canonical URL, preserving input order."""
    unique, seen = [], set()
    for document in documents:
        key = canonicalize_url(document.url)
        if key and key not in seen:
            seen.add(key)
            unique.append(document)
    return unique


def _within_time_window(document: ResearchDocument, cluster: list[ResearchDocument],
                        max_gap_days: int) -> bool:
    if document.published_at is None:
        return True
    dated = [item.published_at for item in cluster if item.published_at is not None]
    if not dated:
        return True
    return min(abs((document.published_at - stamp).total_seconds()) for stamp in dated) <= max_gap_days * 86400


def cluster_documents(documents: list[ResearchDocument], *,
                      similarity_threshold: float = 0.62,
                      max_gap_days: int = 7) -> list[EventTimeline]:
    """Group similar headlines into tentative timelines; this does not verify events."""
    if not 0.0 <= similarity_threshold <= 1.0:
        raise ValueError("similarity_threshold must be between 0.0 and 1.0")
    if max_gap_days < 0:
        raise ValueError("max_gap_days cannot be negative")
    clusters: list[list[ResearchDocument]] = []
    for document in deduplicate_documents(documents):
        best_index, best_score = None, 0.0
        for index, cluster in enumerate(clusters):
            if not _within_time_window(document, cluster, max_gap_days):
                continue
            score = max(_title_similarity(document.title, item.title) for item in cluster)
            if score >= similarity_threshold and score > best_score:
                best_index, best_score = index, score
        if best_index is None:
            clusters.append([document])
        else:
            clusters[best_index].append(document)

    events = []
    for cluster in clusters:
        dated = [doc.published_at for doc in cluster if doc.published_at is not None]
        identity = "|".join(sorted(doc.document_id for doc in cluster))
        countries = sorted({str(doc.metadata.get("source_country") or doc.country_code)
                            for doc in cluster
                            if doc.metadata.get("source_country") or doc.country_code})
        languages = sorted({doc.language for doc in cluster if doc.language})
        events.append(EventTimeline(
            event_id="event-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16],
            title=cluster[0].title,
            documents=sorted(cluster, key=lambda doc: (
                doc.published_at is None, doc.published_at or datetime.max
            )),
            countries=countries, languages=languages,
            first_published_at=min(dated) if dated else None,
            last_published_at=max(dated) if dated else None,
        ))
    return sorted(events, key=lambda event: (
        event.first_published_at is None, event.first_published_at or datetime.max
    ))


def render_event_timelines(events: list[EventTimeline]) -> str:
    """Render a concise, explicitly tentative event-cluster report."""
    lines = ["## Tentative event clusters", "",
             "> These are groups of similar media reports, not verified events or proof of corroboration.", ""]
    if not events:
        return "\n".join(lines + ["_No event clusters found._", ""])
    for event in events:
        lines.extend([f"### {event.title}", f"- Cluster: `{event.event_id}`",
                      f"- Reports: {len(event.documents)}",
                      f"- Source countries: {', '.join(event.countries) or 'unknown'}",
                      f"- Languages: {', '.join(event.languages) or 'unknown'}"])
        if event.first_published_at:
            lines.append(f"- Publication span: {event.first_published_at.isoformat()} — {event.last_published_at.isoformat()}")
        else:
            lines.append("- Publication span: unknown")
        for document in event.timeline:
            published = document.published_at.isoformat() if document.published_at else "undated"
            lines.append(f"  - {published}: [{document.title}]({document.url})")
        lines.append("")
    return "\n".join(lines)
