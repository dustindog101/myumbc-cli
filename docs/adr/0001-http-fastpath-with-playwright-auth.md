# ADR 0001: HTTP Fastpath with Playwright Authentication Fallback

## Status
Accepted

## Context
myUMBC (`https://my.umbc.edu`) pages are server-rendered with standard HTML and semantic CSS classes. Spawning a full Chromium browser process for every command adds 3–6 seconds of latency and substantial memory overhead. However, logging into UMBC requires SAML SSO with Duo 2-Factor Authentication, which is highly dynamic and best automated using Playwright.

## Decision
1. All data reading operations run over raw HTTP/1.1 with cached session cookies (`Cookie: _myumbc_session=...; umbc_roles=...`).
2. Authentication uses Playwright with automated form completion and macOS SMS 2FA extraction to complete the Shibboleth SAML assertion and extract updated cookies.
3. Every CLI invocation first runs a lightweight HTTP health check (<100ms). If valid, requests complete in milliseconds. If expired, the CLI prompts or automatically triggers the SSO login flow.

## Consequences
- Fast sub-150ms CLI response times.
- Zero browser processes spawned during regular daily usage.
- High resilience across network conditions.
