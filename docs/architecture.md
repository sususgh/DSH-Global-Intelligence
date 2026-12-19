# Architecture

## Design

DSH-GI has a domain-neutral core and independently replaceable connectors.

- **Models:** normalized sources, documents, claims, requests, and results.
- **Source registry:** identity and descriptive metadata for each source.
- **Citation validation:** checks that claims point to retrieved documents and registered sources.
- **Research engine:** invokes connectors selected by domain and isolates connector failures.
- **Report renderer:** produces Markdown while retaining evidence labels, source links, dates, and caveats.
- **Event clustering:** canonical URL deduplication and conservative title-similarity grouping into tentative timelines.
- **Connectors:** adapters for national and international public data sources.

## Current live connector: GDELT DOC 2.0

The first live integration searches GDELT's public DOC 2.0 article-list endpoint. It returns news documents with canonical article URLs, titles, publication timestamps, language labels, source-country labels, and publisher-domain metadata. The connector defaults to a rolling seven-day window and a conservative result limit.

GDELT's source-country operator accepts country names without spaces or two-character FIPS codes. Do not assume those codes are interchangeable with ISO-3166 alpha-2 codes. Language filters use GDELT language names or supported language codes.

The API may throttle requests. The connector surfaces HTTP/network failures through the research engine's warning channel; callers should cache results and avoid rapid repeated requests. An article is a reported item, not proof of its claims.

## Official-source connector: UN News RSS

The UN News connector consumes the official news service RSS feeds for the six UN official languages. It preserves feed language, publication time, article URL, summary, and the institutional publisher identity. Items are classified as official institutional publications. This is not an independent corroboration of UN statements. The feeds are global-language feeds and do not provide country-level filtering; a country-filtered CLI query therefore relies on GDELT.

## Event clustering and timelines

`events.py` first canonicalizes URLs to remove fragments and common tracking parameters, then groups reports with sufficiently similar normalized headline tokens. Publication times constrain grouping to a configurable window. Each cluster retains its source documents, country and language labels, and a publication-time-sorted timeline.

This is deliberately a heuristic. It does not prove that reports refer to the same real-world event, establish corroboration, assess source independence, or automatically translate and semantically match different-language headlines. A cluster is a navigation aid for human review, not a verified event record. Event IDs are deterministic for the same set of document IDs.

## Evidence model

The core distinguishes primary sources, official statements, academic research, journalism, expert analysis, AI hypotheses, and unknown material. These labels describe evidence type, not an automatic truth score. A government source is authoritative for what that government published, but not necessarily neutral or independently verified.

## Time and jurisdiction

Documents carry publication and retrieval timestamps. Legal connectors should populate jurisdiction; news and event connectors should preserve event time in metadata where known. Original-language text should be retained when translations are added.

## Connector contract

A connector implements `name`, `domains`, and `search(request)`. It should use permitted public endpoints, preserve canonical URLs and publication metadata, avoid silently rewriting source text, report uncertainty and rate-limit failures, and never fabricate documents or citations.

## Roadmap

1. Core models, registry, citation checks, report renderer, and offline demo.
2. GDELT news connector and repeatable CLI search. (Implemented in early form.)
3. Official UN News RSS connector across six official languages. (Implemented.)
4. News deduplication and tentative event timelines. (Implemented in heuristic form.)
5. Additional independent news sources and source-independence assessment.
6. Legal connectors by jurisdiction, prioritizing official gazettes and court portals.
7. Scholarly metadata and open research connectors.
8. Political and defense/security public-policy sources.
9. Optional LLM synthesis behind explicit configuration and citation validation.
10. DSH plugin integration, packaging, security review, and release automation.

This roadmap is a plan, not a claim that integrations already exist.
