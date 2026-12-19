from datetime import UTC, datetime, timedelta

import pytest

from dsh_global_intelligence.events import (\n    canonicalize_url,\n    cluster_documents,\n    deduplicate_documents,\n)
from dsh_global_intelligence.models import Domain, EvidenceType, ResearchDocument


def doc(document_id, title, url=None, *, days_ago=0, country=None, language="English"):
    published = datetime(2026, 12, 19, tzinfo=UTC) - timedelta(days=days_ago) if days_ago is not None else None
    return ResearchDocument(
        document_id=document_id, title=title, url=url or f"https://example.org/{document_id}",
        source_id="test-source", domain=Domain.NEWS, evidence_type=EvidenceType.JOURNALISM,
        published_at=published, country_code=country, language=language,
        metadata={"source_country": country} if country else {},
    )


def test_canonicalize_url_removes_tracking_and_fragment():
    assert canonicalize_url("HTTPS://www.Example.org/story/?utm_source=feed&fbclid=abc#comments") == "https://example.org/story"


def test_duplicate_urls_are_removed_even_with_tracking_variants():
    first = doc("one", "Headline", "https://example.org/story?utm_source=a")
    second = doc("two", "Different title", "https://example.org/story?utm_medium=b")
    assert deduplicate_documents([first, second]) == [first]


def test_similar_headlines_form_one_cluster_with_timeline():
    older = doc("older", "Major earthquake strikes northern Japan", days_ago=1, country="Japan")
    newer = doc("newer", "Major earthquake strikes northern Japan region", days_ago=0, country="Germany")
    events = cluster_documents([newer, older])
    assert len(events) == 1
    assert len(events[0].documents) == 2
    assert events[0].timeline == [older, newer]
    assert events[0].countries == ["Germany", "Japan"]


def test_unrelated_headlines_remain_separate():
    first = doc("one", "Central bank cuts interest rates")
    second = doc("two", "Volcano eruption closes regional airport")
    assert len(cluster_documents([first, second])) == 2


def test_different_languages_are_not_assumed_to_be_translations():
    first = doc("one", "Earthquake strikes northern Japan", language="English")
    second = doc("two", "Erdbeben erschüttert Nordjapan", language="German")
    assert len(cluster_documents([first, second])) == 2


def test_undated_documents_can_cluster_by_similar_title():
    first = doc("one", "Flooding forces thousands to evacuate", days_ago=None)
    second = doc("two", "Flooding forces thousands to evacuate city", days_ago=None)
    events = cluster_documents([first, second])
    assert len(events) == 1
    assert events[0].first_published_at is None


def test_old_reports_do_not_cluster_outside_time_window():
    first = doc("one", "Major earthquake strikes northern Japan", days_ago=30)
    second = doc("two", "Major earthquake strikes northern Japan", days_ago=0)
    assert len(cluster_documents([first, second], max_gap_days=7)) == 2


def test_cluster_id_is_deterministic_for_same_documents():
    documents = [doc("one", "Storm damages coastal villages"), doc("two", "Storm damages coastal villages region")]
    assert cluster_documents(documents)[0].event_id == cluster_documents(documents)[0].event_id


def test_invalid_threshold_and_time_window_are_rejected():
    with pytest.raises(ValueError):
        cluster_documents([], similarity_threshold=1.1)
    with pytest.raises(ValueError):
        cluster_documents([], max_gap_days=-1)
