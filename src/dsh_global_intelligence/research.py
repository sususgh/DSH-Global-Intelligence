"""Pluggable research orchestration interfaces."""

from typing import Protocol

from .models import Domain, ResearchDocument, ResearchRequest, ResearchResult


class ResearchConnector(Protocol):
    name: str
    domains: tuple[Domain, ...]

    def search(self, request: ResearchRequest) -> list[ResearchDocument]:
        """Return normalized documents discovered by this connector."""


class ResearchEngine:
    def __init__(self, connectors: list[ResearchConnector] | None = None) -> None:
        self.connectors = connectors or []

    def add_connector(self, connector: ResearchConnector) -> None:
        self.connectors.append(connector)

    def run(self, request: ResearchRequest) -> ResearchResult:
        result = ResearchResult(request=request)
        selected = [
            connector
            for connector in self.connectors
            if not request.domains or any(domain in connector.domains for domain in request.domains)
        ]
        for connector in selected:
            try:
                result.documents.extend(connector.search(request))
            except Exception as exc:  # noqa: BLE001 - isolate third-party connector failures
                result.warnings.append(f"Connector {connector.name} failed: {exc}")
        if not selected:
            result.warnings.append("No connector is configured for the requested research scope.")
        return result
