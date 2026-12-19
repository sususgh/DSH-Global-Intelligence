"""Structured, provenance-aware country profile models and JSON persistence."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any


class ProfileSection(StrEnum):
    OVERVIEW = "overview"
    HISTORY = "history"
    GOVERNMENT = "government"
    CONSTITUTION_AND_LAW = "constitution_and_law"
    PUBLIC_POLICY = "public_policy"
    ECONOMY = "economy"
    EDUCATION = "education"
    HEALTH = "health"
    SOCIETY = "society"
    CULTURE = "culture"
    LANGUAGES = "languages"
    CUSTOMS_AND_TRADITIONS = "customs_and_traditions"
    INTERNATIONAL_RELATIONS = "international_relations"
    SCIENCE_AND_TECHNOLOGY = "science_and_technology"
    DEFENSE_AND_SECURITY = "defense_and_security"
    GEOGRAPHY_AND_ENVIRONMENT = "geography_and_environment"


class FactStatus(StrEnum):
    CURRENT = "current"
    HISTORICAL = "historical"
    PROPOSED = "proposed"
    DISPUTED = "disputed"
    UNDER_REVIEW = "under_review"


def _datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


@dataclass(slots=True)
class ProfileFact:
    """One bounded claim in a country profile, with traceable evidence."""

    fact_id: str
    section: ProfileSection
    statement: str
    source_document_ids: list[str]
    status: FactStatus = FactStatus.CURRENT
    valid_from: datetime | None = None
    valid_until: datetime | None = None
    observed_at: datetime | None = None
    region: str | None = None
    community: str | None = None
    language: str | None = None
    perspective: str | None = None
    caveats: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.fact_id.strip() or not self.statement.strip():
            raise ValueError("fact_id and statement cannot be empty")
        if not self.source_document_ids or any(not item.strip() for item in self.source_document_ids):
            raise ValueError("every profile fact must reference at least one source document")
        if self.valid_from and self.valid_until and self.valid_until < self.valid_from:
            raise ValueError("valid_until cannot be earlier than valid_from")


@dataclass(slots=True)
class CountryProfile:
    """Country-level index; detailed claims live in individually sourced facts."""

    country_code: str
    country_name: str
    facts: list[ProfileFact] = field(default_factory=list)
    official_name: str | None = None
    capital: str | None = None
    profile_language: str = "en"
    updated_at: datetime | None = None
    coverage_notes: list[str] = field(default_factory=list)
    missing_sections: list[ProfileSection] = field(
        default_factory=lambda: list(ProfileSection)
    )

    def __post_init__(self) -> None:
        self.country_code = self.country_code.strip().upper()
        if len(self.country_code) != 2 or not self.country_code.isalpha():
            raise ValueError("country_code must be a two-letter ISO 3166-1 alpha-2 code")
        if not self.country_name.strip():
            raise ValueError("country_name cannot be empty")
        ids = [fact.fact_id for fact in self.facts]
        if len(ids) != len(set(ids)):
            raise ValueError("fact_id values must be unique within a country profile")
        populated_sections = {fact.section for fact in self.facts}
        self.missing_sections = [
            section for section in self.missing_sections if section not in populated_sections
        ]

    def facts_for(self, section: ProfileSection) -> list[ProfileFact]:
        return [fact for fact in self.facts if fact.section == section]

    def add_fact(self, fact: ProfileFact) -> None:
        if any(existing.fact_id == fact.fact_id for existing in self.facts):
            raise ValueError(f"duplicate profile fact: {fact.fact_id}")
        self.facts.append(fact)
        if fact.section in self.missing_sections:
            self.missing_sections.remove(fact.section)


@dataclass(slots=True)
class CountryProfileRegistry:
    """In-memory registry with explicit JSON import/export."""

    _profiles: dict[str, CountryProfile] = field(default_factory=dict)

    def register(self, profile: CountryProfile, *, replace: bool = False) -> None:
        code = profile.country_code
        if code in self._profiles and not replace:
            raise ValueError(f"country profile already registered: {code}")
        self._profiles[code] = profile

    def get(self, country_code: str) -> CountryProfile | None:
        return self._profiles.get(country_code.strip().upper())

    def list_all(self) -> list[CountryProfile]:
        return sorted(self._profiles.values(), key=lambda item: item.country_name.casefold())

    def coverage(self, country_code: str) -> dict[str, int]:
        profile = self.get(country_code)
        if profile is None:
            raise KeyError(country_code)
        populated = {fact.section for fact in profile.facts}
        return {
            "sections_with_facts": len(populated),
            "sections_missing": len(profile.missing_sections),
            "facts": len(profile.facts),
            "facts_without_sources": sum(not fact.source_document_ids for fact in profile.facts),
        }

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {"schema_version": 1, "profiles": [_profile_to_dict(p) for p in self.list_all()]}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return target

    @classmethod
    def load(cls, path: str | Path) -> CountryProfileRegistry:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1:
            raise ValueError("unsupported country profile schema_version")
        registry = cls()
        for item in payload.get("profiles", []):
            registry.register(_profile_from_dict(item))
        return registry


def _profile_to_dict(profile: CountryProfile) -> dict[str, Any]:
    result = asdict(profile)
    result["missing_sections"] = [section.value for section in profile.missing_sections]
    result["facts"] = []
    for fact in profile.facts:
        item = asdict(fact)
        item["section"] = fact.section.value
        item["status"] = fact.status.value
        for key in ("valid_from", "valid_until", "observed_at"):
            item[key] = getattr(fact, key).isoformat() if getattr(fact, key) else None
        result["facts"].append(item)
    result["updated_at"] = profile.updated_at.isoformat() if profile.updated_at else None
    return result


def _profile_from_dict(item: dict[str, Any]) -> CountryProfile:
    facts = []
    for raw in item.get("facts", []):
        facts.append(ProfileFact(
            fact_id=raw["fact_id"],
            section=ProfileSection(raw["section"]),
            statement=raw["statement"],
            source_document_ids=raw["source_document_ids"],
            status=FactStatus(raw.get("status", "current")),
            valid_from=_datetime(raw.get("valid_from")),
            valid_until=_datetime(raw.get("valid_until")),
            observed_at=_datetime(raw.get("observed_at")),
            region=raw.get("region"),
            community=raw.get("community"),
            language=raw.get("language"),
            perspective=raw.get("perspective"),
            caveats=raw.get("caveats", []),
        ))
    return CountryProfile(
        country_code=item["country_code"],
        country_name=item["country_name"],
        facts=facts,
        official_name=item.get("official_name"),
        capital=item.get("capital"),
        profile_language=item.get("profile_language", "en"),
        updated_at=_datetime(item.get("updated_at")),
        coverage_notes=item.get("coverage_notes", []),
        missing_sections=[ProfileSection(value) for value in item.get(
            "missing_sections", [section.value for section in ProfileSection]
        )],
    )


__all__ = [
    "CountryProfile", "CountryProfileRegistry", "FactStatus", "ProfileFact", "ProfileSection",
]
