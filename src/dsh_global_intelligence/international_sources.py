"""Curated international public-source directory for country research.

URLs point to institutional landing pages, not guarantees of country-level coverage.
Check each source's scope, publication date, methodology, and reuse terms.
"""

from .models import Domain, EvidenceType, Source
from .sources import SourceRegistry


INTERNATIONAL_SOURCES = (
    Source("un-data", "UNdata", "https://data.un.org/", "United Nations",
           source_type=EvidenceType.PRIMARY_SOURCE,
           domains=(Domain.POLITICS, Domain.POLICY, Domain.SCIENCE)),
    Source("world-bank-data", "World Bank Open Data", "https://data.worldbank.org/",
           "World Bank", source_type=EvidenceType.PRIMARY_SOURCE,
           domains=(Domain.POLICY, Domain.SCIENCE)),
    Source("who", "World Health Organization", "https://www.who.int/",
           "World Health Organization", source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.SCIENCE, Domain.POLICY)),
    Source("unesco", "UNESCO", "https://www.unesco.org/",
           "United Nations Educational, Scientific and Cultural Organization",
           source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.CULTURE, Domain.CUSTOMS, Domain.SCIENCE, Domain.POLICY)),
    Source("ilo", "International Labour Organization", "https://www.ilo.org/",
           "International Labour Organization", source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.POLICY, Domain.LAW, Domain.SCIENCE)),
    Source("oecd", "OECD", "https://www.oecd.org/",
           "Organisation for Economic Co-operation and Development",
           source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.POLICY, Domain.SCIENCE, Domain.POLITICS)),
    Source("unhcr", "UNHCR", "https://www.unhcr.org/",
           "United Nations High Commissioner for Refugees",
           source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.POLICY, Domain.INTERNATIONAL_EVENTS)),
    Source("un-treaties", "United Nations Treaty Collection",
           "https://treaties.un.org/", "United Nations",
           source_type=EvidenceType.PRIMARY_SOURCE,
           domains=(Domain.LAW, Domain.POLITICS)),
    Source("wipo", "WIPO", "https://www.wipo.int/",
           "World Intellectual Property Organization",
           source_type=EvidenceType.OFFICIAL_STATEMENT,
           domains=(Domain.LAW, Domain.SCIENCE, Domain.POLICY)),
    Source("openalex", "OpenAlex", "https://openalex.org/",
           "OurResearch", source_type=EvidenceType.ACADEMIC_RESEARCH,
           domains=(Domain.SCIENCE,)),
)


def build_international_source_registry() -> SourceRegistry:
    registry = SourceRegistry()
    for source in INTERNATIONAL_SOURCES:
        registry.register(source)
    return registry
