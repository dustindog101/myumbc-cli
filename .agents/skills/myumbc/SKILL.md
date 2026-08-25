---
name: myumbc
description: Query and automate myUMBC (my.umbc.edu). Use when the user asks to check myUMBC, view student profile, check degree progress, view cumulative GPA, inspect billing/tuition balances (Due Now / Total Balance), audit Financial Aid and SAP status, view course registration status, check holds and parking citations, search the campus directory for people (faculty/staff/students), check campus events, or run SSO login with SMS 2FA.
---

# myUMBC CLI

A production CLI for **myUMBC** (`https://my.umbc.edu`).

All read commands execute via direct HTTP in `<150ms` using cached session cookies with zero browser overhead. When authentication expires, automated SSO runs via Playwright with real-time macOS Messages SMS 2FA code extraction.

Always prefer running commands with `--json` when ingesting data for structured reasoning or tool piping.

## Installation

If `myumbc` is not found in `$PATH`:

```bash
git clone https://github.com/dustindog101/myumbc-cli.git
cd myumbc-cli && ./install.sh
```

## Commands

Run `myumbc <command>` from any directory:

| Command | Output / Behavior |
|---|---|
| `myumbc profile` | Dashboard: Student Name, ID, Advisor, Advocate, GPA, Degree %, Balances, Alerts |
| `myumbc about` | Identity: Campus ID, username, Library ID, email aliases, directory status |
| `myumbc degree` | Academics: Progress %, major, minor, requirement breakdown, Degree Audit link |
| `myumbc grades` | Academics: Cumulative GPA, transcript links |
| `myumbc billing` | Financials: Due Now balance, Total Balance, residency classification, payment link |
| `myumbc finaid` | Financials: SAP status audit table (GPA & Progress %), To-Do list, counselor |
| `myumbc registration` | Registration: Enrollment eligibility, schedule builder link |
| `myumbc notifs` | Alerts: Urgent holds (parking citations, past due accounts, FAFSA) and campus posts |
| `myumbc search "<query>"` | Directory: Search people (names, titles, departments, emails, phones, offices) |
| `myumbc events` | Campus: Upcoming events, workshops, fairs, meeting times, locations |
| `myumbc all --json` | Aggregate: Concurrently fetch and dump all 8 portal tabs in parallel (<3.5s) |
| `myumbc status` | Session: Instant (<120ms) probe verifying session health & user identity |
| `myumbc login` | Auth: Automated SSO login with macOS SMS 2FA code interception |
| `myumbc login --manual` | Auth: Visible browser window for manual login |
| `myumbc logout` | Auth: Clear session cookies |

Every command accepts `--json` to output clean, parseable JSON instead of formatted terminal text.

## Recipes

### 1. Daily Briefing & Identity Check
```bash
myumbc status
myumbc profile --json
```
Extract `student`, `advising`, `degree`, `billing`, and `alerts`.

### 2. Financial Holds & Billing
```bash
myumbc billing --json
myumbc notifs --json
```
If `due_now` > $0 or `alerts` contains financial/parking holds, alert the user with the direct payment portal URL (`https://my.umbc.edu/go/payments-and-billing`).

### 3. Degree & Academic Audit
```bash
myumbc degree --json
myumbc finaid --json
```
Check degree completion %, requirement breakdown, and SAP compliance standards (GPA and progress pace).

### 4. Look Up Faculty / Staff / Students
```bash
myumbc search "<Name>" --json
```
Returns list of matching people with verified `@umbc.edu` email, office phone, and building/room.

### 5. Automated Session Refresh
When `myumbc status` indicates expired session:
```bash
myumbc login
```
Automatically submits credentials from `config.json` and reads the 6-digit Duo passcode directly from macOS Messages (`~/Library/Messages/chat.db`).

## Rules

1. **Production Binary**: Always invoke `myumbc <command>`, never Python scripts directly.
2. **HTTP-First**: Never spawn a browser for read commands. Use direct HTTP requests (<150ms).
3. **JSON Flag**: Append `--json` whenever the output is being consumed by an agent or piped.
4. **Skill Maintenance**: Any change to `myumbc` commands, options, or parser schemas **must update this `SKILL.md` and `docs/CLI_REFERENCE.md` in the same commit**.
