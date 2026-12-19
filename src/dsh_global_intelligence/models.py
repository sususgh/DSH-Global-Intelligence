"""Shared, dependency-free research data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


def utc_now() -> datetime:
    return datetime.now(UTC)


class Domain(StrEnum):
    LAW = "law"
    SCIENCE = "science"
    POLITICS = "politics"
    DEFENSE_SECURITY = "defense_security"
    NEWS = "news"
    INTERNATIONAL_EVENTS = "international_events"
    POLICY = "policy"
    CULTURE = "culture"
    CUSTOMS = "customs"


class EvidenceType(StrEnum):
    PRIMARY_SOURCE = "primary_source"
    OFFICIAL_STATEMENT = "official_statement"
    ACADEMIC_RESEARCH = "academic_research"
    JOURNALISM = "journalism"
    EXPERT_ANALYSIS = "expert_analysis"
    AI_HYPOTHESIS = "ai_hypothesis"
    UNKNOWN = "unknown"


@dataclass(slots=True)
class Source:
    source_id: str
    name: str
    url: str
    publisher: str
    country_code: str | None = None
    language: str | None = None
    source_type: EvidenceType = EvidenceType.UNKNOWN
    domains: tuple[Domain, ...] = ()
    terms_url: str | None = None
    notes: str = ""


@dataclass(slots=True)
class ResearchDocument:
    document_id: str
    title: str
    url: str
    source_id: str
    domain: Domain
    evidence_type: EvidenceType
    published_at: datetime | None = None
    retrieved_at: datetime = field(default_factory=utc_now)
    jurisdiction: str | None = None
    country_code: str | None = None
    language: str | None = None
    original_text: str | None = None
    translated_text: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ResearchClaim:
    claim_id: str
    text: str
    evidence_type: EvidenceType
    source_document_ids: list[str] = field(default_factory=list)
    confidence: float | None = None
    caveats: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.confidence is not None and not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")


@dataclass(slots=True)
class ResearchRequest:
    query: str
    domains: tuple[Domain, ...] = ()
    countries: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    as_of: datetime | None = None


@dataclass(slots=True)
class ResearchResult:
    request: ResearchRequest
    documents: list[ResearchDocument] = field(default_factory=list)
    claims: list[ResearchClaim] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=utc_now)
