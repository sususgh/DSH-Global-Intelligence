"""ISO 3166-1 country and territory profile initialization."""

from __future__ import annotations

from .country_profiles import CountryProfile, CountryProfileRegistry, ProfileSection


def iso_country_profiles() -> list[CountryProfile]:
    """Build empty profile shells from the ISO 3166-1 dataset provided by pycountry."""
    try:
        import pycountry
    except ImportError as exc:
        raise RuntimeError(
            "ISO country catalog requires pycountry; install the project dependencies."
        ) from exc

    profiles = []
    for country in pycountry.countries:
        code = country.alpha_2
        name = country.name
        profile = CountryProfile(
            country_code=code,
            country_name=name,
            official_name=getattr(country, "official_name", None),
            missing_sections=list(ProfileSection),
            coverage_notes=[
                "Initialized from ISO 3166-1 metadata only.",
                "No country-specific legal, policy, cultural, or other factual research has been populated.",
            ],
        )
        profiles.append(profile)
    return sorted(profiles, key=lambda item: item.country_name.casefold())


def initialize_country_registry(*, replace: bool = False) -> CountryProfileRegistry:
    registry = CountryProfileRegistry()
    for profile in iso_country_profiles():
        registry.register(profile, replace=replace)
    return registry
