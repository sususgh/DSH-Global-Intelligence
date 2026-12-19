"""Curated national government portal directory.

This is a deliberately small, reviewable seed catalog, not a claim of exhaustive
coverage. Add entries only after checking ownership, jurisdiction, and URL.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfficialPortal:
    country_code: str
    name: str
    url: str
    institution: str
    scope: str
    language: str | None = None
    notes: str = ""


PORTALS = (
    OfficialPortal("DE", "Federal Government", "https://www.bundesregierung.de/",
                   "German Federal Government", "Federal executive and policy announcements", "de"),
    OfficialPortal("DE", "Federal Ministry of Justice", "https://www.bmj.de/",
                   "German Federal Ministry of Justice", "Federal justice and legislation information", "de"),
    OfficialPortal("DE", "Federal Statistical Office", "https://www.destatis.de/",
                   "Statistisches Bundesamt", "Official statistics", "de"),
    OfficialPortal("US", "USA.gov", "https://www.usa.gov/",
                   "U.S. General Services Administration", "Federal government services and agencies", "en"),
    OfficialPortal("US", "Congress.gov", "https://www.congress.gov/",
                   "Library of Congress", "Federal legislation and congressional activity", "en"),
    OfficialPortal("GB", "GOV.UK", "https://www.gov.uk/",
                   "UK Government", "Government services, policy and guidance", "en"),
    OfficialPortal("GB", "Legislation.gov.uk", "https://www.legislation.gov.uk/",
                   "The National Archives", "UK legislation", "en"),
    OfficialPortal("FR", "Service-Public.fr", "https://www.service-public.fr/",
                   "French public administration", "Public services and administrative guidance", "fr"),
    OfficialPortal("JP", "e-Gov Japan", "https://www.e-gov.go.jp/",
                   "Government of Japan", "Government information and administrative services", "ja"),
    OfficialPortal("IN", "National Portal of India", "https://www.india.gov.in/",
                   "Government of India", "National government information", "en"),
    OfficialPortal("CN", "Chinese Government", "https://www.gov.cn/",
                   "State Council of the People's Republic of China", "Central government information", "zh"),
    OfficialPortal("AU", "Australian Government", "https://www.australia.gov.au/",
                   "Australian Government", "National government information", "en"),
)


def portals_for_country(country_code: str) -> list[OfficialPortal]:
    code = country_code.strip().upper()
    return [portal for portal in PORTALS if portal.country_code == code]


def list_portals() -> list[OfficialPortal]:
    return sorted(PORTALS, key=lambda portal: (portal.country_code, portal.name))
