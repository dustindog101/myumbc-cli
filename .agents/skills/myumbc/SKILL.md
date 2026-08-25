---
name: myumbc
description: Query and automate myUMBC (my.umbc.edu). Use when the user asks to check myUMBC, view student profile, check degree progress, view cumulative GPA, inspect billing/tuition balances (Due Now / Total Balance), audit Financial Aid and SAP status, view registration status, check holds and parking citations, search campus directory for people, view campus events, or run SSO login with SMS 2FA.
---

# myUMBC CLI

A clean, fast command-line interface for **myUMBC** (`https://my.umbc.edu`).

All read commands execute via direct HTTP in `<150ms` using cached session cookies with zero browser overhead. When authentication expires, automated SSO runs via Playwright with real-time macOS Messages SMS 2FA code extraction.

Always prefer running commands with `--json` when ingesting data for structured reasoning or tool piping.

## Commands

Run from `/Users/king/Desktop/school files/tools/myumbc-cli` using `./main.py <command>` or via the global alias `myumbc <command>`.

| Command | Output / Behavior |
|---|---|
| `./main.py profile` | Dashboard: Student Name, ID, Advisor, Advocate, GPA, Degree %, Balances, Alerts |
| `./main.py about` | Identity: Campus ID, username, Library ID, email aliases, directory status |
| `./main.py degree` | Academics: Progress %, major, minor, requirement breakdown, Degree Audit link |
| `./main.py grades` | Academics: Cumulative GPA, transcript links |
| `./main.py billing` | Financials: Due Now balance, Total Balance, residency classification, payment link |
| `./main.py finaid` | Financials: SAP status audit table (GPA & Progress %), To-Do list, counselor |
| `./main.py registration` | Registration: Enrollment eligibility, schedule builder link |
| `./main.py notifs` | Alerts: Urgent holds (parking citations, past due accounts, FAFSA) and campus posts |
| `./main.py search "<query>"` | Directory: Search people (names, titles, departments, emails, phones, offices) |
| `./main.py events` | Campus: Upcoming events, workshops, fairs, meeting times, locations |
| `./main.py all --json` | Aggregate: Concurrently fetch and dump all 8 portal tabs in parallel |
| `./main.py status` | Session: Instant (<120ms) probe verifying session health & user identity |
| `./main.py login` | Auth: Automated SSO login with macOS SMS 2FA code interception |
| `./main.py login --manual` | Auth: Visible browser window for manual login |
| `./main.py logout` | Auth: Clear session cookies |

Every command accepts `--json` to output clean, parseable JSON instead of formatted terminal text.

## Workflows

### 1. Daily Briefing & Status Check
```bash
./main.py status
./main.py profile --json
```
Extract `student`, `advising`, `degree`, `billing`, and `alerts`.

### 2. Check Financial Holds & Billing
```bash
./main.py billing --json
./main.py notifs --json
```
If `due_now` > $0 or `alerts` contains financial/parking holds, alert the user with the direct payment portal URL (`https://my.umbc.edu/go/payments-and-billing`).

### 3. Academic & Degree Audit
```bash
./main.py degree --json
./main.py finaid --json
```
Check degree completion %, requirement breakdown, and SAP compliance standards (GPA and progress pace).

### 4. Look Up Campus Faculty / Staff
```bash
./main.py search "<Name>" --json
```
Returns list of matching people with verified `@umbc.edu` email, office phone, and building/room.

### 5. Automated Session Refresh
When `./main.py status` indicates expired session:
```bash
./main.py login
```
Automatically submits credentials from `config.json` and reads the 6-digit Duo passcode directly from macOS Messages (`~/Library/Messages/chat.db`).

## Rules

1. **HTTP-First**: Never spawn a browser for read commands. Use direct HTTP requests (<150ms).
2. **JSON Flag**: Append `--json` whenever the output is being consumed by an agent or piped.
3. **Skill Maintenance**: Any change to `myumbc-cli` commands, options, or parser schemas **must update this `SKILL.md` and `docs/CLI_REFERENCE.md` in the same commit**.
