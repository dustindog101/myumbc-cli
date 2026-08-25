# ADR 0002: Modular Deep Parsers and Resilient DOM Extraction

## Status
Accepted

## Context
myUMBC spans diverse information surfaces: billing balances, degree progress, directory listings, notifications, SAP status, and academic grades. Putting all parsing logic into a single monolithic script creates fragility and prevents unit testing.

## Decision
1. Implement a dedicated `core/parsers/` directory where each tab/module has its own single-responsibility parser module (e.g., `profile.py`, `about.py`, `degree.py`, `grades.py`, `billing.py`, `financialaid.py`, `registration.py`, `notifications.py`, `people.py`, `events.py`).
2. Each parser function accepts parsed BeautifulSoup DOM objects or raw HTML and returns a clean, strongly-typed Python dictionary.
3. Fallback extraction rules gracefully degrade if UMBC modifies minor markup classes, ensuring uninterrupted CLI operation.

## Consequences
- Every parser can be individually unit-tested with recorded HTML fixtures.
- Easy extension when new myUMBC features or portal tabs are added.
- CLI formatters and JSON exporters receive consistent data dictionaries.
