# Architecture

## Design

DSH-GI has a domain-neutral core and independently replaceable connectors.

- **Models:** normalized sources, documents, claims, requests, results, and research-domain taxonomy.
- **Source registry:** identity and descriptive metadata for each source.
- **Citation validation:** checks that claims point to retrieved documents and registered sources.
- **Research engine:** invokes connectors selected by domain and isolates connector failures.
- **Report renderer:** produces Markdown while retaining evidence labels, source links, dates, and caveats.
- **Event clustering:** canonical URL deduplication and conservative title-similarity grouping into tentative timelines.
- **Connectors:** adapters for national and international public data sources.

## Country profiles

`country_profiles.py` defines a structured country profile and an in-memory registry. A profile uses an ISO 3166-1 alpha-2 country key and stores individually sourced facts rather than treating descriptive prose as timeless truth. Each fact requires at least one source document ID and can include a section, status (current, historical, proposed, disputed, or under review), validity interval, observation time, region, community, language, perspective, and caveats. The profile tracks sections with missing coverage, and the registry exposes basic coverage counts. The current registry is in-memory only; persistent storage, ISO registry validation, source-document resolution, and country-by-country data population remain future work.

For culture and customs, country-level profiles are only an index. Facts should be scoped to relevant regions and self-described communities where possible, and should record source perspective and date. Never infer that a practice is universal across a country from one report.

## Research-domain taxonomy

The core uses distinct first-class domains:

- `LAW`: constitutions, legislation, regulations, treaties, and court decisions.
- `SCIENCE`: research literature, datasets, methods, and scientific findings.
- `POLITICS`: institutions, elections, diplomacy, political parties, and international relations.
- `POLICY`: public-policy design, adoption, implementation, and evaluation across education, health, migration, labor, taxation, welfare, environment, energy, industry, and digital governance. Policy is distinct from political activity and binding law.
- `DEFENSE_SECURITY`: public defense/security policy, budgets, institutions, history, arms control, and conflict analysis.
- `NEWS` and `INTERNATIONAL_EVENTS`: media reporting and event-monitoring workflows.
- `CULTURE`: languages, literature, arts, music, architecture, history, heritage, and contemporary cultural life.
- `CUSTOMS`: social etiquette, festivals, foodways, clothing, family and life-cycle practices, ceremonies, and local traditions.

A country is not a homogeneous cultural unit. Cultural/customs records should support subnational location and self-described community context, time period, generation, source perspective, and variation. Separate observed/documented practice from a generalization; avoid turning a single source into a universal claim. Sensitive community knowledge, sacred knowledge, and restricted cultural materials must not be collected or republished without appropriate permission and context.

Policy records should distinguish proposals, enacted/adopted policy, effective dates, implementation guidance, amendments, evaluations, and measured outcomes. A press announcement is evidence that an announcement was made, not proof that the policy was implemented or effective.

## Current live connector: GDELT DOC 2.0

The first live integration searches GDELT's public DOC 2.0 article-list endpoint. It returns news documents with canonical article URLs, titles, publication timestamps, language labels, source-country labels, and publisher-domain metadata. The connector defaults to a rolling seven-day window and a conservative result limit.

GDELT's source-country operator accepts country names without spaces or two-character FIPS codes. Do not assume those codes are interchangeable with ISO-3166 alpha-2 codes. Language filters use GDELT language names or supported language codes.

The API may throttle requests. The connector surfaces HTTP/network failures through the research engine's warning channel; callers should cache results and avoid rapid repeated requests. An article is a reported item, not proof of its claims.

## Official-source connector: UN News RSS

The UN News connector consumes the official news service RSS feeds for the six UN official languages. It preserves feed language, publication time, article URL, summary, and the institutional publisher identity. Items are classified as official institutional publications. This is not an independent corroboration of UN statements. The feeds are global-language feeds and do not provide country-level filtering; a country-filtered CLI query therefore relies on GDELT.

## Event clustering and timelines

`events.py` first canonicalizes URLs to remove fragments and common tracking parameters, then groups reports with sufficiently similar normalized headline tokens. Publication times constrain grouping to a configurable window. Each cluster retains its source documents, country and language labels, and a publication-time-sorted timeline.

This is deliberately a heuristic. It does not prove that reports refer to the same real-world event, establish corroboration, assess source independence, or automatically translate and semantically match different-language headlines. A cluster is a navigation aid for human review, not a verified event record. Event IDs are deterministic for the same set of document IDs.


## ISO country catalog and local persistence

`country_catalog.py` uses the ISO 3166-1 dataset exposed by `pycountry` to initialize country and territory profile shells. This supplies identifiers and package-provided names only; it does not assert sovereignty, resolve territorial disputes, or populate factual country research. The CLI writes these shells to a versioned JSON registry. The registry validates its schema version, preserves sourced fact metadata and can be loaded again for coverage review. JSON is a simple local persistence format; concurrent writers, remote synchronization, database migrations, and automated source refresh are not implemented.

## International public-source directory

`international_sources.py` registers a curated starting set of international institutional and research-data portals. Registry entries describe publisher, landing URL, evidence type, and broad research domains. They are discovery metadata, not harvested source documents, and do not imply that a portal has comprehensive coverage for a given jurisdiction. National official-source discovery and source-specific connectors are separate roadmap items.


## National portal directory

`official_portals.py` provides a small manually curated directory of national government and public-institution landing pages. Entries identify country, institution, scope, language, and URL. The seed catalog currently covers selected institutions in a limited set of countries; it is not exhaustive and does not discover every ministry, parliament, court, or local authority. New entries require ownership and jurisdiction review.

## Feed change monitoring

`monitoring.py` parses RSS 2.0 and Atom feeds, stores a local JSON snapshot, and detects newly observed or removed feed item IDs. Each CLI invocation performs one poll. Recurring operation must be scheduled externally (for example, Windows Task Scheduler or cron). Feed changes are leads for human review, not verification of the underlying announcement, legal status, or factual claims. The current implementation does not fetch arbitrary web pages, crawl portals, or infer legal amendments.

## Country comparison

`comparison.py` compares sourced profile facts by shared taxonomy section and preserves source-document IDs. Empty sections remain explicit coverage gaps. The renderer avoids treating absence of collected data as evidence that a country lacks a policy, institution, or cultural practice. It does not generate rankings or normative scores.
## Evidence model

The core distinguishes primary sources, official statements, academic research, journalism, expert analysis, AI hypotheses, and unknown material. These labels describe evidence type, not an automatic truth score. A government source is authoritative for what that government published, but not necessarily neutral or independently verified.

## Time, jurisdiction, and context

Documents carry publication and retrieval timestamps. Legal connectors should populate jurisdiction; policy connectors should preserve announcement, adoption, effective, amendment, and evaluation dates where available. News and event connectors should preserve event time in metadata where known. Culture/customs records should preserve original language, location/community context, time period, source perspective, and collection method. Original-language text should be retained when translations are added.

## Connector contract

A connector implements `name`, `domains`, and `search(request)`. It should use permitted public endpoints, preserve canonical URLs and publication metadata, avoid silently rewriting source text, report uncertainty and rate-limit failures, and never fabricate documents or citations.

## Roadmap

1. Core models, registry, citation checks, report renderer, and offline demo.
2. GDELT news connector and repeatable CLI search. (Implemented in early form.)
3. Official UN News RSS connector across six official languages. (Implemented.)
4. News deduplication and tentative event timelines. (Implemented in heuristic form.)
5. Policy-source connectors and a structured policy lifecycle schema.
6. Culture/customs source catalog with community-context and provenance fields.
7. Additional independent news sources and source-independence assessment.
8. Legal connectors by jurisdiction, prioritizing official gazettes and court portals.
9. Scholarly metadata and open research connectors.
10. Political and defense/security public-policy sources.
11. Optional LLM synthesis behind explicit configuration and citation validation.
12. DSH plugin integration, packaging, security review, and release automation.

This roadmap is a plan, not a claim that integrations already exist.
