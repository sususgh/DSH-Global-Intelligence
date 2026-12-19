from dsh_global_intelligence.models import Domain


def test_policy_culture_and_customs_are_first_class_research_domains():
    assert Domain.POLICY.value == "policy"
    assert Domain.CULTURE.value == "culture"
    assert Domain.CUSTOMS.value == "customs"


def test_new_domains_are_distinct_from_politics_and_law():
    assert Domain.POLICY != Domain.POLITICS
    assert Domain.CULTURE != Domain.CUSTOMS
    assert Domain.CUSTOMS != Domain.LAW
