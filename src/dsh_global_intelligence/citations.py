"""Validation helpers for claim and source traceability."""

from dataclasses import dataclass

from .models import ResearchClaim, ResearchDocument
from .sources import SourceRegistry


@dataclass(slots=True)
class CitationIssue:
    claim_id: str
    code: str
    message: str


def validate_claim_citations(
    claims: list[ResearchClaim],
    documents: list[ResearchDocument],
    registry: SourceRegistry,
) -> list[CitationIssue]:
    by_id = {document.document_id: document for document in documents}
    issues: list[CitationIssue] = []
    for claim in claims:
        if not claim.source_document_ids:
            issues.append(CitationIssue(claim.claim_id, "missing_citation", "Claim has no source document."))
            continue
        for document_id in claim.source_document_ids:
            document = by_id.get(document_id)
            if document is None:
                issues.append(CitationIssue(claim.claim_id, "unknown_document", f"Unknown document: {document_id}"))
            elif not registry.contains(document.source_id):
                issues.append(CitationIssue(claim.claim_id, "unregistered_source", f"Document source is not registered: {document.source_id}"))
    return issues
