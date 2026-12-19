"""Command-line interface for DSH Global Intelligence."""

import argparse
from pathlib import Path

from .connectors.gdelt import GDELTNewsConnector
from .connectors.un_news import UNNewsRSSConnector
from .country_catalog import initialize_country_registry
from .country_profiles import CountryProfileRegistry
from .comparison import compare_profiles, render_comparison_markdown
from .monitoring import FeedMonitor
from .official_portals import list_portals, portals_for_country
from .events import cluster_documents, render_event_timelines
from .international_sources import build_international_source_registry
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
    news_parser.add_argument("--country", action="append", default=[],
                             help="Country name or GDELT FIPS code; repeatable")
    news_parser.add_argument("--language", action="append", default=[],
                             help="Language name or code; repeatable")
    news_parser.add_argument("--timespan", default="7d",
                             help="GDELT look-back window, e.g. 24h, 7d, 2w")
    news_parser.add_argument("--limit", type=int, default=50, help="GDELT articles (1-250)")
    news_parser.add_argument("--events", action="store_true",
                             help="Group similar reports into tentative event timelines")

    init_parser = subparsers.add_parser(
        "countries-init", help="Initialize empty country/territory profile shells from ISO 3166-1"
    )
    init_parser.add_argument("--output", default="data/country_profiles.json",
                             help="JSON registry path")
    init_parser.add_argument("--force", action="store_true",
                             help="Explicitly replace an existing registry file")

    show_parser = subparsers.add_parser("country-show", help="Show a country profile")
    show_parser.add_argument("code", help="ISO 3166-1 alpha-2 code")
    show_parser.add_argument("--file", default="data/country_profiles.json")

    coverage_parser = subparsers.add_parser("country-coverage",
                                            help="Show country profile coverage")
    coverage_parser.add_argument("--code", help="One ISO alpha-2 code; omit to list all")
    coverage_parser.add_argument("--file", default="data/country_profiles.json")

    subparsers.add_parser("sources-list", help="List curated international public-source entries")

    portal_parser = subparsers.add_parser("portals-list", help="List curated national official portals")
    portal_parser.add_argument("--country", help="Filter by ISO alpha-2 country code")

    compare_parser = subparsers.add_parser("compare-countries",
                                           help="Compare sourced facts in two country profiles")
    compare_parser.add_argument("left", help="First ISO alpha-2 country code")
    compare_parser.add_argument("right", help="Second ISO alpha-2 country code")
    compare_parser.add_argument("--file", default="data/country_profiles.json")

    monitor_parser = subparsers.add_parser("monitor-feed",
                                           help="Check one public RSS/Atom feed for changes")
    monitor_parser.add_argument("url", help="RSS or Atom feed URL")
    monitor_parser.add_argument("--state", default="data/feed_monitor_state.json",
                                help="Local feed snapshot state file")

    args = parser.parse_args()
    if args.command == "demo":
        print(render_markdown_report(build_demo_result()))
        return
    if args.command == "countries-init":
        target = Path(args.output)
        if target.exists() and not args.force:
            parser.error(f"{target} already exists; pass --force to replace it")
        registry = initialize_country_registry()
        registry.save(target)
        print(f"Initialized {len(registry.list_all())} ISO country/territory profiles: {target}")
        print("These are empty profile shells, not researched country facts.")
        return
    if args.command in {"country-show", "country-coverage"}:
        registry = CountryProfileRegistry.load(args.file)
        if args.command == "country-show":
            profile = registry.get(args.code)
            if profile is None:
                parser.error(f"country profile not found: {args.code}")
            print(f"# {profile.country_name} ({profile.country_code})")
            print(f"Official name: {profile.official_name or 'Not recorded'}")
            print(f"Facts: {len(profile.facts)}")
            print("Missing sections: " + ", ".join(s.value for s in profile.missing_sections))
            for fact in profile.facts:
                print(f"- [{fact.section.value}] {fact.statement} (sources: "
                      f"{', '.join(fact.source_document_ids)})")
        elif args.code:
            print(registry.coverage(args.code))
        else:
            for profile in registry.list_all():
                counts = registry.coverage(profile.country_code)
                print(f"{profile.country_code} | {profile.country_name} | "
                      f"{counts['facts']} facts | {counts['sections_missing']} sections missing")
        return
    if args.command == "portals-list":
        portals = portals_for_country(args.country) if args.country else list_portals()
        for portal in portals:
            print(f"{portal.country_code} | {portal.name} | {portal.url} | {portal.scope}")
        if not portals:
            print("No curated portal entries for this country yet.")
        return
    if args.command == "compare-countries":
        registry = CountryProfileRegistry.load(args.file)
        left = registry.get(args.left)
        right = registry.get(args.right)
        if left is None or right is None:
            parser.error("both country profiles must exist; initialize the catalog first")
        print(render_comparison_markdown(compare_profiles(left, right)))
        return
    if args.command == "monitor-feed":
        change = FeedMonitor(args.state).check(args.url)
        print(f"Feed changed: {change.changed}")
        print(f"New items: {len(change.added_items)}")
        for item in change.added_items:
            print(f"- {item.title} | {item.url} | {item.published or 'date not supplied'}")
        print(f"Removed item IDs: {len(change.removed_item_ids)}")
        print(f"Snapshot: {args.state}")
        return
    if args.command == "sources-list":
        for source in build_international_source_registry().list_all():
            print(f"{source.source_id} | {source.name} | {source.url}")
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
        ("UN News is an official UN publication; it is not an independent corroboration "
         "of UN institutional statements."),
        ("UN News feeds are global-language feeds and do not support country filtering; "
         "country-filtered searches use GDELT only."),
    ])
    print(render_markdown_report(result))
    if args.events:
        print(render_event_timelines(cluster_documents(result.documents)))


if __name__ == "__main__":
    main()
