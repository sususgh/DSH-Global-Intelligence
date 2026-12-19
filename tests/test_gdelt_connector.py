import json
from unittest.mock import patch

from dsh_global_intelligence.connectors.gdelt import (
    SOURCE_ID,
    GDELTNewsConnector,
    _parse_seendate,
    gdelt_source,
)
from dsh_global_intelligence.models import Domain, EvidenceType, ResearchRequest


class FakeResponse:
    def __init__(self, payload: str):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload.encode("utf-8")


def test_gdelt_source_is_explicitly_journalism():
    source = gdelt_source()
    assert source.source_id == SOURCE_ID
    assert source.source_type == EvidenceType.JOURNALISM
    assert Domain.NEWS in source.domains


def test_query_adds_country_and_language_filters():
    connector = GDELTNewsConnector()
    query = connector.build_query(
        ResearchRequest("climate policy", countries=("Germany", "US"), languages=("English",))
    )
    assert query == "climate policy sourcecountry:germany sourcecountry:us sourcelang:english"


def test_search_normalizes_articles_and_preserves_provenance():
    payload = {
        "articles": [
            {
                "url": "https://example.org/story",
                "title": "Example headline",
                "seendate": "20261219T090000Z",
                "sourcecountry": "Germany",
                "language": "German",
                "domain": "example.org",
            },
            {"url": "", "title": "invalid record"},
            "malformed record",
        ]
    }
    connector = GDELTNewsConnector()
    with patch(
        "dsh_global_intelligence.connectors.gdelt.urlopen",
        return_value=FakeResponse(json.dumps(payload)),
    ):
        docs = connector.search(ResearchRequest("example", domains=(Domain.NEWS,)))

    assert len(docs) == 1
    assert docs[0].title == "Example headline"
    assert docs[0].source_id == SOURCE_ID
    assert docs[0].evidence_type == EvidenceType.JOURNALISM
    assert docs[0].published_at.isoformat() == "2026-12-19T09:00:00+00:00"
    assert docs[0].language == "German"
    assert docs[0].country_code is None
    assert docs[0].metadata["source_country"] == "Germany"


def test_search_rejects_non_json_error_page():
    connector = GDELTNewsConnector()
    with patch(
        "dsh_global_intelligence.connectors.gdelt.urlopen",
        return_value=FakeResponse("GDELT query error"),
    ):
        try:
            connector.search(ResearchRequest("test"))
        except RuntimeError as exc:
            assert "non-JSON" in str(exc)
        else:
            raise AssertionError("invalid response should fail")


def test_connector_limits_record_count():
    try:
        GDELTNewsConnector(max_records=251)
    except ValueError:
        pass
    else:
        raise AssertionError("record limit must be enforced")


def test_invalid_seendate_is_unknown_not_fatal():
    assert _parse_seendate("not-a-date") is None


def test_unrelated_domain_skips_network_call():
    connector = GDELTNewsConnector()
    with patch("dsh_global_intelligence.connectors.gdelt.urlopen") as mocked:
        assert connector.search(ResearchRequest("quantum", domains=(Domain.SCIENCE,))) == []
        mocked.assert_not_called()
