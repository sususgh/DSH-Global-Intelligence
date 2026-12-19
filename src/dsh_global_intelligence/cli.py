"""Command-line interface for DSH Global Intelligence."""

import argparse

from .connectors.gdelt import GDELTNewsConnector
from .connectors.un_news import UNNewsRSSConnector
from .events import cluster_documents, render_event_timelines
from .models import Domain, EvidenceType, ResearchClaim, ResearchRequest, ResearchResult
from .reports import render_markdown_report
from .research import ResearchEngine


def build_demo_result() -> ResearchResult:
    request = ResearchRequest(
        "Demonstration of source-traceable global research",
        domains=(Domain.NEWS, Domain.INTERNATIONAL_EVENTS),
    )
    claim = ResearchClaim(
        "demo-claim-001",
        "This is a demonstration record, not a current-events assertion.",
        EvidenceType.AI_HYPOTHESIS,
        caveats=["Replace this sample with claims supported by retrieved source documents."],
    )
    return ResearchResult(
        request=request,
        claims=[claim],
        warnings=["Demo mode uses synthetic sample data and makes no live web requests."],
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="dsh-gi", description="DSH Global Intelligence")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("demo", help="Render an offline demonstration report")
    news_parser = subparsers.add_parser(
        "news-search", help="Search GDELT media coverage and official UN News feeds"
    )
    news_parser.add_argument("query", help="Search terms or a quoted phrase")
    news_parser.add_argument(
        "--country", action="append", default=[],
        help="Country name or GDELT FIPS code; repeatable",
    )
    news_parser.add_argument(
        "--language", action="append", default=[],
        help="Language name or code; repeatable",
    )
    news_parser.add_argument(
        "--timespan", default="7d", help="GDELT look-back window, e.g. 24h, 7d, 2w"
    )
    news_parser.add_argument("--limit", type=int, default=50, help="GDELT articles (1-250)")
    news_parser.add_argument(
        "--events", action="store_true",
        help="Group similar reports into tentative event timelines",
    )

    args = parser.parse_args()
    if args.command == "demo":
        print(render_markdown_report(build_demo_result()))
        return

    engine = ResearchEngine([
        GDELTNewsConnector(timespan=args.timespan, max_records=args.limit),
        UNNewsRSSConnector(),
    ])
    request = ResearchRequest(
        query=args.query,
        domains=(Domain.NEWS, Domain.INTERNATIONAL_EVENTS),
        countries=tuple(args.country),
        languages=tuple(args.language),
    )
    result = engine.run(request)
    result.warnings.extend([
        "GDELT indexes media coverage; articles are leads, not independently verified facts.",
        "UN News is an official UN publication; it is not an independent corroboration "
        "of UN institutional statements.",
        "UN News feeds are global-language feeds and do not support country filtering; "
        "country-filtered searches use GDELT only.",
    ])
    print(render_markdown_report(result))
    if args.events:
        print(render_event_timelines(cluster_documents(result.documents)))


if __name__ == "__main__":
    main()
