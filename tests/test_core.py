from dsh_global_intelligence.citations import validate_claim_citations
from dsh_global_intelligence.models import (
    Domain,
    EvidenceType,
    ResearchClaim,
    ResearchDocument,
    ResearchRequest,
    ResearchResult,
    Source,
)
from dsh_global_intelligence.reports import render_markdown_report
from dsh_global_intelligence.sources import SourceRegistry


def test_source_registry_registers_and_rejects_duplicates():
    registry = SourceRegistry()
    source = Source("un", "United Nations", "https://www.un.org/", "United Nations")
    registry.register(source)
    assert registry.get("un") == source
    try:
        registry.register(source)
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate source should fail")


def test_citation_validation_detects_unregistered_source():
    registry = SourceRegistry()
    document = ResearchDocument(
        "doc-1", "Example", "https://example.org", "example", Domain.NEWS, EvidenceType.JOURNALISM
    )
    claim = ResearchClaim("claim-1", "A test claim", EvidenceType.JOURNALISM, ["doc-1"])
    issues = validate_claim_citations([claim], [document], registry)
    assert [issue.code for issue in issues] == ["unregistered_source"]


def test_report_marks_evidence_type_and_limitations():
    result = ResearchResult(
        request=ResearchRequest("test", domains=(Domain.SCIENCE,)),
        claims=[ResearchClaim("c1", "A test finding", EvidenceType.ACADEMIC_RESEARCH)],
    )
    report = render_markdown_report(result)
    assert "[academic_research]" in report
    assert "No documents retrieved" in report


def test_claim_confidence_is_bounded():
    try:
        ResearchClaim("bad", "invalid", EvidenceType.UNKNOWN, confidence=1.5)
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-range confidence should fail")
