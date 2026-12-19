from unittest.mock import patch

from dsh_global_intelligence.models import Domain, EvidenceType, ResearchRequest


def _un_news_module():
    from dsh_global_intelligence.connectors import un_news

    return un_news


RSS = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><item>
<title>UN report on climate resilience</title>
<link>https://news.un.org/en/story/2026/12/1234567</link>
<pubDate>Sat, 19 Dec 2026 10:00:00 GMT</pubDate>
<description>New climate resilience report published.</description>
</item></channel></rss>"""


def test_un_news_source_is_classified_as_official_institutional_news():
    un_news = _un_news_module()
    source = un_news.un_news_source()
    assert source.source_id == "un-news-rss"
    assert source.source_type == EvidenceType.OFFICIAL_STATEMENT
    assert Domain.POLITICS in source.domains


def test_language_catalog_covers_six_un_official_languages():
    un_news = _un_news_module()
    assert set(un_news.LANGUAGES) == {"en", "fr", "es", "ar", "ru", "zh"}


def test_rss_entries_are_normalized_with_provenance():
    un_news = _un_news_module()
    connector = un_news.UNNewsRSSConnector()
    with patch.object(connector, "_fetch_feed", return_value=RSS):
        docs = connector.search(ResearchRequest("climate resilience", languages=("English",)))
    assert len(docs) == 1
    assert docs[0].title == "UN report on climate resilience"
    assert docs[0].source_id == "un-news-rss"
    assert docs[0].evidence_type == EvidenceType.OFFICIAL_STATEMENT
    assert docs[0].language == "English"
    assert docs[0].published_at.isoformat() == "2026-12-19T10:00:00+00:00"
    assert docs[0].metadata["publisher"] == "United Nations"


def test_query_filters_feed_items_locally():
    un_news = _un_news_module()
    connector = un_news.UNNewsRSSConnector()
    with patch.object(connector, "_fetch_feed", return_value=RSS):
        assert connector.search(ResearchRequest("space telescope", languages=("en",))) == []


def test_country_filter_is_not_misrepresented_as_supported():
    un_news = _un_news_module()
    connector = un_news.UNNewsRSSConnector()
    with patch.object(connector, "_fetch_feed") as fetch:
        assert connector.search(ResearchRequest("climate", countries=("Germany",))) == []
        fetch.assert_not_called()


def test_unrelated_domain_skips_feed_fetch():
    un_news = _un_news_module()
    connector = un_news.UNNewsRSSConnector()
    with patch.object(connector, "_fetch_feed") as fetch:
        assert connector.search(ResearchRequest("climate", domains=(Domain.SCIENCE,))) == []
        fetch.assert_not_called()


def test_malformed_xml_is_reported():
    un_news = _un_news_module()
    connector = un_news.UNNewsRSSConnector()
    with patch.object(connector, "_fetch_feed", return_value=b"<rss><broken>"):
        try:
            connector.search(ResearchRequest("climate", languages=("en",)))
        except RuntimeError as exc:
            assert "invalid XML" in str(exc)
        else:
            raise AssertionError("malformed feed should fail")


def test_date_parser_handles_invalid_values():
    un_news = _un_news_module()
    assert un_news._parse_date("not a date") is None
