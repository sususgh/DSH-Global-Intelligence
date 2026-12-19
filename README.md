# DSH Global Intelligence

**DSH-GI** is an open, modular research platform for public information across law, science, politics, public policy, defense and security, global news, international events, culture, and social customs.

> Status: early development. This repository provides the engineering foundation and extension interfaces; it is not a complete global database.

## Principles

- Source-first provenance for every sourced claim.
- Country, region, community, and legal-jurisdiction awareness.
- Separate publication time, event time, effective date, and retrieval time.
- Clearly distinguish primary sources, official statements, journalism, academic research, expert analysis, oral-history/ethnographic material, and AI hypotheses.
- Preserve original-language material alongside translations and transliterations.
- Respect source terms, privacy, copyright, cultural protocols, and applicable law.
- Avoid treating a country, ethnicity, religion, or community as culturally uniform.

## Research domains

1. **Law:** constitutions, legislation, regulations, treaties, court decisions, and legal institutions.
2. **Science:** scholarly papers, datasets, methods, clinical/public-health research, and scientific findings.
3. **Politics:** political institutions, elections, parties, diplomacy, international relations, and governance.
4. **Public policy:** education, health, housing, migration, labor, taxation, welfare, environment, energy, industry, digital policy, implementation, and evaluation. Policy is tracked separately from politics and law so proposals, adopted policies, implementation, and outcomes are not conflated.
5. **Defense and security:** public policy, budgets, organizations, history, arms control, and conflict analysis. This is for research and public-interest understanding, not operational attack guidance.
6. **News and international events:** multilingual reporting, event monitoring, and historical timelines.
7. **Culture:** history, languages, literature, arts, music, architecture, heritage, museums, and contemporary cultural life.
8. **Customs and traditions:** everyday etiquette, festivals, foodways, clothing, family and life-cycle customs, ceremonies, and regional/community traditions.
9. **Cited research synthesis:** reports with traceable sources, uncertainty, and limitations.

Culture and customs must be recorded with context: country is not a proxy for ethnicity or community; customs vary by region, generation, religion, class, urban/rural setting, and individual. Distinguish documented practice, historical description, official heritage recognition, and living community perspectives.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
dsh-gi demo
dsh-gi news-search "climate policy" --timespan 7d --limit 25 --events
pytest
```

The demo uses local synthetic data and requires no API key or network access. The news-search command uses the public GDELT DOC 2.0 API and UN News RSS feeds and therefore requires internet access. GDELT source-country filters accept country names or two-character FIPS codes (not necessarily ISO alpha-2 codes).

## Current integrations

- **GDELT DOC 2.0:** recent multilingual news article discovery. Results preserve article URL, title, observed publication timestamp, source language, source-country label, publisher domain, and image metadata. The connector does not claim that articles are true or independent corroboration.
- **UN News RSS:** official United Nations news feeds in the six UN official languages (English, French, Spanish, Arabic, Russian, and Chinese). Items are classified as official institutional publications, not independent verification. Country filtering is not supported by these global feeds.
- **Tentative event clustering:** canonical URL deduplication, conservative headline similarity grouping, publication timelines, and country/language summaries. This is a reporting-cluster heuristic, not event verification. Headlines in different languages are not automatically recognized as translations.

Policy, culture, and customs are first-class research domains. The country-profile schema is implemented as a provenance-aware framework: each fact requires source document IDs and can record status, validity dates, region, community, language, perspective, and caveats. The registry tracks missing sections and coverage counts. This is a data model, not a pre-populated global country database; country facts must be added from reviewed sources.


## Country profiles and source directory

Install the project (including its ISO catalog dependency), then initialize empty country/territory profile shells:

```bash
dsh-gi countries-init
dsh-gi country-show DE
dsh-gi country-coverage --code DE
dsh-gi country-coverage
dsh-gi sources-list
```

The default registry is written to `data/country_profiles.json`. Use `--output` to choose another path. Existing files are never overwritten unless `--force` is explicitly supplied. ISO 3166-1 country/territory metadata comes from the `pycountry` package. The registry stores sourced facts as JSON and rejects unknown schema versions. It is currently a local JSON store, not a synchronized database.

The curated international source directory includes UNdata, World Bank Open Data, WHO, UNESCO, ILO, OECD, UNHCR, the UN Treaty Collection, WIPO, and OpenAlex. These are starting points for research, not a complete list of national government portals and not evidence that every source covers every country or topic. Verify jurisdiction, source scope, date, methodology, and reuse terms before using material.


## National portals, change monitoring, and country comparison

The initial national portal directory is intentionally curated and incomplete. List entries with:

```bash
dsh-gi portals-list
dsh-gi portals-list --country DE
```

Check a public RSS/Atom feed for new or removed entries and persist its snapshot locally:

```bash
dsh-gi monitor-feed "https://example.gov/news/rss.xml"
```

The monitor performs one poll per invocation. Run it periodically using an operating-system scheduler or automation service to create recurring monitoring. It stores feed item identifiers, titles, links, publication dates, and a content fingerprint; it does not determine whether an announcement is legally in force or whether a report is true. Use only feeds you are permitted to access, respect their terms and rate limits, and review detected changes before treating them as facts.

Compare available profile facts:

```bash
dsh-gi compare-countries DE JP
```

The comparison reports documented facts and their source IDs by section. Empty sections are labeled as coverage gaps; missing data is not interpreted as a difference between countries. This is not a scorecard or a ranking.

## Project layout

```text
src/dsh_global_intelligence/
  models.py       Shared research models and domain taxonomy
  country_profiles.py  Sourced country-profile schema and coverage registry
  sources.py      Source registry
  citations.py    Citation validation
  events.py       News deduplication and tentative event timelines
  research.py     Pluggable research orchestration
  reports.py      Markdown research reports
  cli.py          Local demo and news-search commands
  connectors/     GDELT and official UN News data adapters
tests/
docs/
```

## Data-source strategy

Prioritize primary public sources: national legislation portals, official policy documents, parliamentary records, statistical agencies, government departments, international organizations, universities, open scholarly repositories, national museums and archives, and community-led cultural heritage institutions. Candidate international sources include the UN system, WHO, UNESCO, ILO, OECD, World Bank, WIPO, and national public institutions. Each source must be assessed individually; registry inclusion is not an endorsement of every statement it publishes.

For culture and customs, use community-led and locally authored sources wherever possible. Record source perspective, collection method, location, date, and whether a practice is historical, contemporary, widespread, localized, contested, or changing. Do not infer a universal custom from one anecdote.

## Configuration and development

Copy `.env.example` for optional integrations. Never commit API keys or credentials.

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```

See [docs/architecture.md](docs/architecture.md) and [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under Apache-2.0; see [LICENSE](LICENSE).
