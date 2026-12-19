# Architecture

## Design

DSH-GI has a domain-neutral core and independently replaceable connectors.

- **Models:** normalized sources, documents, claims, requests, and results.
- **Source registry:** identity and descriptive metadata for each source.
- **Citation validation:** checks that claims point to retrieved documents and registered sources.
- **Research engine:** invokes connectors selected by domain and isolates connector failures.
- **Report renderer:** produces Markdown while retaining evidence labels, source links, dates, and caveats.
- **Connectors:** future adapters for national and international public data sources.

## Evidence model

The core distinguishes primary sources, official statements, academic research, journalism, expert analysis, AI hypotheses, and unknown material. These labels describe evidence type, not an automatic truth score. A government source is authoritative for what that government published, but not necessarily neutral or independently verified.

## Time and jurisdiction

Documents carry publication and retrieval timestamps. Legal connectors should populate jurisdiction; news and event connectors should preserve event time in metadata where known. Original-language text should be retained when translations are added.

## Connector contract

A connector implements `name`, `domains`, and `search(request)`. It should use permitted public endpoints, preserve canonical URLs and publication metadata, avoid silently rewriting source text, report uncertainty and rate-limit failures, and never fabricate documents or citations.

## Roadmap

1. Core models, registry, citation checks, report renderer, and offline demo.
2. Connector SDK, source catalog, and multilingual normalization.
3. News and international-event connectors with deduplication and event timelines.
4. Legal connectors by jurisdiction, prioritizing official gazettes and court portals.
5. Scholarly metadata and open research connectors.
6. Political and defense/security public-policy sources.
7. Optional LLM synthesis behind explicit configuration and citation validation.
8. DSH plugin integration, packaging, security review, and release automation.

This roadmap is a plan, not a claim that integrations already exist.
