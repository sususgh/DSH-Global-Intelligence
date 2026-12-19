"""Structured, provenance-aware country profile models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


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
        if not self.source_document_ids:
            raise ValueError("every profile fact must reference at least one source document")
        if self.valid_from and self.valid_until and self.valid_until < self.valid_from:
            raise ValueError("valid_until cannot be earlier than valid_from")


@dataclass(slots=True)
class CountryProfile:
    """A country-level index; detailed claims live in individually sourced facts."""

    country_code: str
    country_name: str
    facts: list[ProfileFact] = field(default_factory=list)
    official_name: str | None = None
    capital: str | None = None
    profile_language: str = "en"
    updated_at: datetime | None = None
    coverage_notes: list[str] = field(default_factory=list)
    missing_sections: list[ProfileSection] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.country_code = self.country_code.strip().upper()
        if len(self.country_code) != 2 or not self.country_code.isalpha():
            raise ValueError("country_code must be a two-letter ISO 3166-1 alpha-2 code")
        if not self.country_name.strip():
            raise ValueError("country_name cannot be empty")
        ids = [fact.fact_id for fact in self.facts]
        if len(ids) != len(set(ids)):
            raise ValueError("fact_id values must be unique within a country profile")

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
    """In-memory registry; persistent storage can be added behind this interface."""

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
        return {
            "sections_with_facts": len({fact.section for fact in profile.facts}),
            "sections_missing": len(profile.missing_sections),
            "facts": len(profile.facts),
            "facts_without_sources": sum(not fact.source_document_ids for fact in profile.facts),
        }


__all__ = [
    "CountryProfile",
    "CountryProfileRegistry",
    "FactStatus",
    "ProfileFact",
    "ProfileSection",
]