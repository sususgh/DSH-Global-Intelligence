"""Command-line interface for DSH Global Intelligence."""

import argparse

from .models import Domain, EvidenceType, ResearchClaim, ResearchRequest, ResearchResult
from .reports import render_markdown_report


def build_demo_result() -> ResearchResult:
    request = ResearchRequest("Demonstration of source-traceable global research", domains=(Domain.NEWS, Domain.INTERNATIONAL_EVENTS), countries=("DE", "UN"))
    claim = ResearchClaim("demo-claim-001", "This is a demonstration record, not a current-events assertion.", EvidenceType.AI_HYPOTHESIS, caveats=["Replace this sample with claims supported by retrieved source documents."])
    return ResearchResult(request=request, claims=[claim], warnings=["Demo mode uses synthetic sample data and makes no live web requests."])


def main() -> None:
    parser = argparse.ArgumentParser(prog="dsh-gi", description="DSH Global Intelligence")
    parser.add_argument("command", choices=("demo",), help="Command to execute")
    if parser.parse_args().command == "demo":
        print(render_markdown_report(build_demo_result()))


if __name__ == "__main__":
    main()
