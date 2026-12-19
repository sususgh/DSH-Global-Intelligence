from dsh_global_intelligence.country_catalog import iso_country_profiles
from dsh_global_intelligence.country_profiles import ProfileSection


def test_iso_catalog_initializes_empty_profiles_with_all_sections_missing():
    profiles = iso_country_profiles()
    assert len(profiles) > 200
    assert len({profile.country_code for profile in profiles}) == len(profiles)
    germany = next(profile for profile in profiles if profile.country_code == "DE")
    assert germany.country_name
    assert germany.facts == []
    assert set(germany.missing_sections) == set(ProfileSection)
    assert any("empty profile shells" in note for note in germany.coverage_notes)
