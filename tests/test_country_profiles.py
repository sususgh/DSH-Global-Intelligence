from dsh_global_intelligence.country_profiles import (
    CountryProfile,
    CountryProfileRegistry,
    FactStatus,
    ProfileFact,
    ProfileSection,
)


def make_fact(fact_id="de-law-001", section=ProfileSection.CONSTITUTION_AND_LAW):
    return ProfileFact(
        fact_id=fact_id,
        section=section,
        statement="Example sourced fact.",
        source_document_ids=["doc-official-001"],
        status=FactStatus.CURRENT,
    )


def test_country_code_is_normalized_and_profile_can_be_registered():
    profile = CountryProfile(country_code="de", country_name="Germany")
    registry = CountryProfileRegistry()
    registry.register(profile)
    assert registry.get("DE") is profile


def test_country_code_must_be_iso_alpha2_shaped():
    try:
        CountryProfile(country_code="DEU", country_name="Germany")
    except ValueError as exc:
        assert "two-letter ISO" in str(exc)
    else:
        raise AssertionError("invalid country code should fail")


def test_profile_fact_requires_source_document_ids():
    try:
        ProfileFact(
            fact_id="fact-1",
            section=ProfileSection.CULTURE,
            statement="An unsupported statement.",
            source_document_ids=[],
        )
    except ValueError as exc:
        assert "at least one source" in str(exc)
    else:
        raise AssertionError("unsourced fact should fail")


def test_profile_facts_can_be_filtered_by_section():
    profile = CountryProfile(country_code="DE", country_name="Germany", facts=[make_fact()])
    assert len(profile.facts_for(ProfileSection.CONSTITUTION_AND_LAW)) == 1
    assert profile.facts_for(ProfileSection.CULTURE) == []


def test_adding_fact_updates_missing_section_coverage():
    profile = CountryProfile(
        country_code="DE",
        country_name="Germany",
        missing_sections=[ProfileSection.CULTURE],
    )
    profile.add_fact(make_fact("de-culture-001", ProfileSection.CULTURE))
    assert profile.missing_sections == []


def test_registry_rejects_duplicate_country_unless_replace_is_explicit():
    registry = CountryProfileRegistry()
    registry.register(CountryProfile(country_code="DE", country_name="Germany"))
    try:
        registry.register(CountryProfile(country_code="DE", country_name="Federal Republic of Germany"))
    except ValueError as exc:
        assert "already registered" in str(exc)
    else:
        raise AssertionError("duplicate profile should fail")


def test_coverage_reports_sections_and_fact_count():
    profile = CountryProfile(
        country_code="DE",
        country_name="Germany",
        facts=[make_fact()],
        missing_sections=[ProfileSection.CULTURE, ProfileSection.ECONOMY],
    )
    registry = CountryProfileRegistry()
    registry.register(profile)
    assert registry.coverage("de") == {
        "sections_with_facts": 1,
        "sections_missing": 2,
        "facts": 1,
        "facts_without_sources": 0,
    }


def test_fact_validity_dates_must_be_ordered():
    from datetime import UTC, datetime

    try:
        ProfileFact(
            fact_id="bad-date",
            section=ProfileSection.PUBLIC_POLICY,
            statement="Invalid date range.",
            source_document_ids=["doc-1"],
            valid_from=datetime(2026, 12, 20, tzinfo=UTC),
            valid_until=datetime(2026, 12, 19, tzinfo=UTC),
        )
    except ValueError as exc:
        assert "valid_until" in str(exc)
    else:
        raise AssertionError("invalid validity range should fail")

def test_country_profile_registry_json_round_trip(tmp_path):
    profile = CountryProfile(
        country_code="DE",
        country_name="Germany",
        facts=[make_fact()],
    )
    registry = CountryProfileRegistry()
    registry.register(profile)
    target = tmp_path / "profiles.json"
    registry.save(target)

    restored = CountryProfileRegistry.load(target)
    result = restored.get("DE")
    assert result is not None
    assert result.country_name == "Germany"
    assert result.facts[0].source_document_ids == ["doc-official-001"]
    assert result.facts[0].section == ProfileSection.CONSTITUTION_AND_LAW


def test_registry_load_rejects_unknown_schema_version(tmp_path):
    target = tmp_path / "profiles.json"
    target.write_text('{"schema_version": 99, "profiles": []}', encoding="utf-8")
    try:
        CountryProfileRegistry.load(target)
    except ValueError as exc:
        assert "schema_version" in str(exc)
    else:
        raise AssertionError("unknown schema version should fail")


def test_existing_facts_are_removed_from_missing_section_coverage():
    profile = CountryProfile(
        country_code="DE",
        country_name="Germany",
        facts=[make_fact()],
    )
    assert ProfileSection.CONSTITUTION_AND_LAW not in profile.missing_sections
