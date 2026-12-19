from dsh_global_intelligence.models import Domain, ResearchRequest
from dsh_global_intelligence.research import ResearchEngine


class NewsConnector:
    name = "sample-news"
    domains = (Domain.NEWS,)

    def search(self, request):
        return []


class BrokenConnector:
    name = "broken"
    domains = (Domain.SCIENCE,)

    def search(self, request):
        raise RuntimeError("sample connector failure")


def test_engine_selects_connectors_by_domain():
    engine = ResearchEngine([NewsConnector(), BrokenConnector()])
    result = engine.run(ResearchRequest("test", domains=(Domain.NEWS,)))
    assert result.warnings == []


def test_engine_isolates_connector_failure():
    engine = ResearchEngine([BrokenConnector()])
    result = engine.run(ResearchRequest("test", domains=(Domain.SCIENCE,)))
    assert len(result.warnings) == 1
    assert "sample connector failure" in result.warnings[0]
