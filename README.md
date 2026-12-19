# DSH Global Intelligence

**DSH-GI** is an open, modular research platform for public information across law, science, politics, defense and security, global news, and international events.

> Status: early development. This repository provides the engineering foundation and extension interfaces; it is not a complete global legal or news database.

## Principles

- Source-first provenance for every sourced claim.
- Country, region, and legal-jurisdiction awareness.
- Separate publication time, event time, and retrieval time.
- Clearly distinguish primary sources, official statements, journalism, academic research, expert analysis, and AI hypotheses.
- Preserve original-language material alongside translations.
- Respect source terms, privacy, copyright, and applicable law.

## Scope

1. Global legal research: legislation, constitutions, regulations, treaties, and court decisions.
2. Science research: papers, datasets, methods, and findings across disciplines.
3. Political research: institutions, public policy, elections, diplomacy, and international relations.
4. Defense and security research: public policy, budgets, organizations, history, arms control, and conflict analysis. This is for research and public-interest understanding, not operational attack guidance.
5. Global news and international-event monitoring.
6. Cited research synthesis and report generation.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
dsh-gi demo
dsh-gi news-search "climate policy" --timespan 7d --limit 25 --events
dsh-gi news-search "public health" --language Chinese --language English --events
pytest
```

The demo uses local synthetic data and requires no API key or network access. The news-search command uses the public GDELT DOC 2.0 API and therefore requires internet access. GDELT source-country filters accept country names or two-character FIPS codes (not necessarily ISO alpha-2 codes).

## Current integrations

- **GDELT DOC 2.0:** recent multilingual news article discovery. Results preserve article URL, title, observed publication timestamp, source language, source-country label, publisher domain, and image metadata. The connector does not claim that articles are true or independent corroboration.
- **UN News RSS:** official United Nations news feeds in the six UN official languages (English, French, Spanish, Arabic, Russian, and Chinese). Items are classified as official institutional publications, not independent verification. Country filtering is not supported by these global feeds.
- **Tentative event clustering:** canonical URL deduplication, conservative headline similarity grouping, publication timelines, and country/language summaries. This is a reporting-cluster heuristic, not event verification. Headlines in different languages are not automatically recognized as translations.

## Project layout

```text
src/dsh_global_intelligence/
  models.py       Shared research and provenance models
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

Prioritize primary public sources: national legislation portals, courts, statistical agencies, government departments, international organizations, universities, and open scholarly repositories. Examples include the United Nations, WHO, World Bank, WIPO, and national public institutions. Each source must be assessed individually; registry inclusion is not an endorsement of every statement it publishes.

## Configuration and development

Copy `.env.example` for optional integrations. Never commit API keys or credentials.

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```

See [docs/architecture.md](docs/architecture.md) and [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under Apache-2.0; see [LICENSE](LICENSE).
