"""Registry for public information sources."""

from dataclasses import dataclass, field

from .models import Source


@dataclass
class SourceRegistry:
    _sources: dict[str, Source] = field(default_factory=dict)

    def register(self, source: Source) -> None:
        if not source.source_id.strip():
            raise ValueError("source_id cannot be empty")
        if source.source_id in self._sources:
            raise ValueError(f"source already registered: {source.source_id}")
        self._sources[source.source_id] = source

    def get(self, source_id: str) -> Source | None:
        return self._sources.get(source_id)

    def list_all(self) -> list[Source]:
        return sorted(self._sources.values(), key=lambda item: item.name.casefold())

    def contains(self, source_id: str) -> bool:
        return source_id in self._sources
