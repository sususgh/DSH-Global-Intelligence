"""Evidence-aware side-by-side country profile comparison."""

from dataclasses import dataclass

from .country_profiles import CountryProfile, ProfileSection


@dataclass(frozen=True, slots=True)
class SectionComparison:
    section: ProfileSection
    left_facts: tuple[str, ...]
    right_facts: tuple[str, ...]
    left_sources: tuple[str, ...]
    right_sources: tuple[str, ...]
    left_missing: bool
    right_missing: bool


@dataclass(frozen=True, slots=True)
class CountryComparison:
    left_code: str
    left_name: str
    right_code: str
    right_name: str
    sections: tuple[SectionComparison, ...]


def compare_profiles(
    left: CountryProfile,
    right: CountryProfile,
    *,
    sections: tuple[ProfileSection, ...] | None = None,
) -> CountryComparison:
    """Compare documented profile content; never infer equivalence from missing data."""
    selected = sections or tuple(ProfileSection)
    rows = []
    for section in selected:
        left_facts = left.facts_for(section)
        right_facts = right.facts_for(section)
        rows.append(SectionComparison(
            section=section,
            left_facts=tuple(fact.statement for fact in left_facts),
            right_facts=tuple(fact.statement for fact in right_facts),
            left_sources=tuple(sorted({
                source_id for fact in left_facts for source_id in fact.source_document_ids
            })),
            right_sources=tuple(sorted({
                source_id for fact in right_facts for source_id in fact.source_document_ids
            })),
            left_missing=section in left.missing_sections or not left_facts,
            right_missing=section in right.missing_sections or not right_facts,
        ))
    return CountryComparison(
        left_code=left.country_code,
        left_name=left.country_name,
        right_code=right.country_code,
        right_name=right.country_name,
        sections=tuple(rows),
    )


def render_comparison_markdown(comparison: CountryComparison) -> str:
    lines = [
        (f"# Country profile comparison: {comparison.left_name} "
         f"({comparison.left_code}) vs {comparison.right_name} ({comparison.right_code})"),
        "",
        ("> This compares available sourced profile records, not the countries' overall "
         "quality or performance. Missing data is not evidence of absence."),
        "",
        "| Section | " + comparison.left_name + " | " + comparison.right_name + " |",
        "|---|---|---|",
    ]
    for row in comparison.sections:
        left = "; ".join(row.left_facts) if row.left_facts else "No sourced profile facts"
        right = "; ".join(row.right_facts) if row.right_facts else "No sourced profile facts"
        if row.left_missing:
            left += " (coverage gap)"
        if row.right_missing:
            right += " (coverage gap)"
        lines.append(f"| {row.section.value} | {left} | {right} |")
        if row.left_sources or row.right_sources:
            lines.append(
                f"| Sources | {', '.join(row.left_sources) or 'None'} | "
                f"{', '.join(row.right_sources) or 'None'} |"
            )
    return "\n".join(lines)
