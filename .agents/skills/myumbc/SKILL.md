---
name: myumbc
description: Query and automate myUMBC (my.umbc.edu). Use when the user asks to check myUMBC, view student profile, check degree progress, view cumulative GPA, inspect billing/tuition balances, audit Financial Aid and SAP status, view course registration and personal term schedules, search the public schedule for sections and open seats, check holds and parking citations, search campus directory for people, view campus events, or authenticate via SSO.
---

# myUMBC CLI

Operational guide for the `myumbc` CLI tool.

Always append `--json` when consuming command output for reasoning or tool piping.

## Installation

If `myumbc` is not in `$PATH`:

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
| `myumbc registration` | Registration: Registration and Schedule Builder shortcuts. Eligibility is unknown. |
| `myumbc schedule` | Your enrolled and waitlisted sections, with instructor, time, room, and class format |
| `myumbc classes <query>` | Public schedule: sections, instructors, meeting times, seats, and waitlists |
| `myumbc notifs` | Alerts: Urgent holds (parking citations, past due accounts, FAFSA) and campus posts |
| `myumbc search "<query>"` | Directory: Search people (names, titles, departments, emails, phones, offices) |
| `myumbc events` | Campus: Upcoming events, workshops, fairs, meeting times, locations |
| `myumbc all --json` | Aggregate: Concurrently fetch and dump all portal sections |
| `myumbc status` | Session: Verify session health & user identity |
| `myumbc login` | Auth: Automated SSO login with macOS SMS 2FA code interception |
| `myumbc login --manual` | Auth: Visible browser window for manual login |
| `myumbc logout` | Auth: Clear session cookies |

## Recipes

### 1. Student Dashboard & Identity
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
If `due_now` > $0 or `alerts` contains financial/parking holds, provide the direct payment portal URL (`https://my.umbc.edu/go/payments-and-billing`).

### 3. Degree & Academic Audit
```bash
myumbc degree --json
myumbc finaid --json
```
Check degree completion %, requirement breakdown, and SAP compliance standards.

### 4. Campus Directory Lookup
```bash
myumbc search "<Name>" --json
```
Returns matching people with verified email, office phone, and building/room.

### 5. Automated Session Refresh
When `myumbc status` indicates expired session:
```bash
myumbc login
```
Automatically submits credentials from `config.json` and reads the 6-digit Duo passcode from macOS Messages.

### 6. Public Schedule of Classes
```bash
myumbc classes --terms --json
myumbc classes IS --term "Spring 2027" --open --json
myumbc classes "IS 410" --term 2272 --json
myumbc classes "database" --career UGRD --open --json
myumbc classes --class-number 2142 --term 2272 --json
```
Use the published section status (`enrl_stat_descr`) and reported seat count (`enrollment_available`) together. Counts can include reserved or shared seats. The public schedule works without a student session and does not establish individual enrollment eligibility.

### 7. Plan from the student's existing enrollment
```bash
myumbc schedule --terms --json
myumbc schedule --term "Spring 2027" --json
myumbc classes IS --term "Spring 2027" --open --json
```
Treat `sections[].status` of `Enrolled` as an existing class and `Waitlisted` as pending. A section can have multiple meeting times. A lecture and a discussion may be separate sections of the same course. Use public search to suggest additional sections. If neither the myUMBC nor Blackboard single sign-on state works, ask the student to sign in through `myumbc login --manual --schedule`.

## Rules

1. **Invoke Binary**: Always run `myumbc <command>`, never internal scripts directly.
2. **Structured Output**: Append `--json` whenever reading data for agent reasoning.
3. **Maintenance**: Every change to `myumbc` commands, options, or parser schemas **must update this `SKILL.md` and `docs/CLI_REFERENCE.md` in the same commit**.
