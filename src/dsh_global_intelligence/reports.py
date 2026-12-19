"""Markdown report generation with explicit evidence labels."""

from .models import ResearchResult


def render_markdown_report(result: ResearchResult) -> str:
    lines = ["# DSH Global Intelligence — Research Report", "", f"**Query:** {result.request.query}", f"**Generated:** {result.generated_at.isoformat()}", f"**Domains:** {', '.join(d.value for d in result.request.domains) or 'all'}", f"**Countries:** {', '.join(result.request.countries) or 'not specified'}", "", "## Findings", ""]
    if result.claims:
        for claim in result.claims:
            confidence = f" (confidence: {claim.confidence:.0%})" if claim.confidence is not None else ""
            lines.append(f"- **[{claim.evidence_type.value}]** {claim.text}{confidence}")
            lines.extend(f"  - Source document: `{doc_id}`" for doc_id in claim.source_document_ids)
            lines.extend(f"  - Caveat: {caveat}" for caveat in claim.caveats)
    else:
        lines.append("_No claims have been produced._")
    lines.extend(["", "## Retrieved documents", ""])
    if result.documents:
        for doc in result.documents:
            published = doc.published_at.isoformat() if doc.published_at else "unknown"
            lines.append(f"- [{doc.title}]({doc.url}) — {doc.evidence_type.value}; published: {published}; source: `{doc.source_id}`")
    else:
        lines.append("_No documents retrieved._")
    lines.extend(["", "## Warnings and limitations", ""])
    lines.extend(f"- {warning}" for warning in result.warnings)
    if not result.warnings:
        lines.append("- Findings depend on configured connectors and available public sources.")
    return "\n".join(lines) + "\n"
