from dsh_global_intelligence.comparison import compare_profiles, render_comparison_markdown
from dsh_global_intelligence.country_profiles import (
    CountryProfile, FactStatus, ProfileFact, ProfileSection,
)
from dsh_global_intelligence.monitoring import FeedItem, FeedMonitor, parse_feed
from dsh_global_intelligence.official_portals import portals_for_country


def test_portal_directory_filters_by_country():
    portals = portals_for_country("de")
    assert portals
    assert all(portal.country_code == "DE" for portal in portals)


def test_rss_feed_parser_extracts_items():
    xml = b"""<?xml version="1.0"?>
    <rss version="2.0"><channel><item><title>New policy</title>
    <link>https://example.gov/policy</link><guid>policy-1</guid>
    <pubDate>Sat, 19 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
    items = parse_feed(xml, "https://example.gov/feed.xml")
    assert len(items) == 1
    assert items[0].title == "New policy"
    assert items[0].item_id == "policy-1"


def test_atom_feed_parser_reads_link_href():
    xml = b"""<?xml version="1.0"?>
    <feed xmlns="http://www.w3.org/2005/Atom"><entry><title>New law</title>
    <id>law-1</id><link href="https://example.gov/law"/>
    <updated>2026-12-19T10:00:00Z</updated></entry></feed>"""
    items = parse_feed(xml, "https://example.gov/atom.xml")
    assert items[0].url == "https://example.gov/law"
    assert items[0].item_id == "law-1"


def test_feed_monitor_detects_first_run_then_no_change_then_new_item(tmp_path):
    monitor = FeedMonitor(tmp_path / "state.json")
    first = (FeedItem("1", "First", "https://example.gov/1"),)
    result1 = monitor.check("https://example.gov/feed", items=first)
    assert result1.changed is True
    assert len(result1.added_items) == 1

    result2 = monitor.check("https://example.gov/feed", items=first)
    assert result2.changed is False
    assert result2.added_items == ()

    second = first + (FeedItem("2", "Second", "https://example.gov/2"),)
    result3 = monitor.check("https://example.gov/feed", items=second)
    assert result3.changed is True
    assert [item.item_id for item in result3.added_items] == ["2"]


def test_country_comparison_keeps_missing_data_explicit():
    left = CountryProfile(
        country_code="DE",
        country_name="Germany",
        facts=[ProfileFact("de-1", ProfileSection.PUBLIC_POLICY, "Example policy",
                           ["source-de"], FactStatus.CURRENT)],
    )
    right = CountryProfile(country_code="JP", country_name="Japan")
    result = compare_profiles(left, right, sections=(ProfileSection.PUBLIC_POLICY,))
    row = result.sections[0]
    assert row.left_facts == ("Example policy",)
    assert row.left_sources == ("source-de",)
    assert row.right_missing is True
    rendered = render_comparison_markdown(result)
    assert "Missing data is not evidence of absence" in rendered
    assert "coverage gap" in rendered


def test_feed_monitor_rejects_non_http_urls(tmp_path):
    import pytest
    from dsh_global_intelligence.monitoring import fetch_feed

    with pytest.raises(ValueError, match="HTTP or HTTPS"):
        fetch_feed("file:///etc/passwd")
