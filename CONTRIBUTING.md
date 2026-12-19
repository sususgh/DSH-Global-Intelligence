# Contributing

Thank you for helping improve DSH Global Intelligence.

## Ground rules

- Keep source provenance attached to every sourced claim.
- Distinguish source evidence from interpretation and AI-generated hypotheses.
- Do not add credentials, private data, or unlawfully obtained material.
- Respect licenses, terms of service, rate limits, and attribution requirements.
- Add tests for new behavior and document connector limitations.
- Prefer small, reviewable pull requests.

## Local checks

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```

## Adding a connector

Implement the `ResearchConnector` protocol in `research.py`, declare supported domains, and return normalized `ResearchDocument` records. Register source metadata separately and include tests for missing fields, duplicate records, and failure handling.
