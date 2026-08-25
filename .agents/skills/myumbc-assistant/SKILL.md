---
name: myumbc-assistant
description: Operational runbook and automation skill for myUMBC (https://my.umbc.edu). Use whenever the user asks to check myUMBC, view student profile or identity info, check degree progress, view cumulative GPA or transcript links, inspect billing balances (Due Now / Total Balance) and residency, audit Financial Aid and SAP status, check registration appointments and schedule builder, monitor urgent holds, parking citations, and FAFSA alerts, search the UMBC Campus Directory for people (faculty/staff/students), check campus events, perform automated SSO logins with macOS SMS 2FA extraction, or export complete myUMBC records as JSON.
---

# 🎓 myUMBC Assistant & CLI Skill

Operational guide for querying, automating, and operating the **myUMBC CLI** toolsuite (`myumbc`).

All operations default to a sub-150ms HTTP fastpath with cached session cookies, with zero browser overhead for regular queries.

---

## ⚡ Quick Reference

Run from the `myumbc-cli` repository root (`./main.py <command>`) or via the global alias `myumbc <command>`:

| Goal | CLI Command | Output / Behavior |
| :--- | :--- | :--- |
| **Student Dashboard** | `./main.py profile` | Profile overview, student ID, advisors, degree progress, balances, alerts (<150ms) |
| **Identity & IDs** | `./main.py about` | Campus ID, username, Library ID, email aliases, directory verification (<150ms) |
| **Degree Progress** | `./main.py degree` | Progress %, major, minor, requirement categories, degree audit links (<150ms) |
| **Grades & GPA** | `./main.py grades` | Cumulative GPA, academic standing, transcript request links (<150ms) |
| **Billing Balances** | `./main.py billing` | Due Now balance, Total Balance, residency classification, SBS links (<150ms) |
| **Financial Aid & SAP** | `./main.py finaid` | SAP compliance audit (GPA & progress rate), To-Dos, counselor contact (<150ms) |
| **Registration** | `./main.py registration` | Enrollment status, registration windows, schedule builder shortcuts (<150ms) |
| **Alerts & Holds** | `./main.py notifs` / `alerts` | Urgent holds (parking fines, past due, FAFSA) and campus group feeds (<150ms) |
| **Search Directory** | `./main.py search "<name>"` | Search campus people: names, titles, departments, emails, phones, offices (<200ms) |
| **Campus Events** | `./main.py events -n 10` | Upcoming campus events, workshops, fairs, meeting times, and locations (<200ms) |
| **Full Portal Dump** | `./main.py all --json` | Concurrently fetches all 8 tabs in parallel (<3.5s) and outputs structured JSON |
| **Session Status** | `./main.py status` / `whoami` | Instant sub-120ms session validity check with user identity |
| **Automated SSO Login** | `./main.py login` | Automated SAML SSO login with real-time macOS SMS 2FA code extraction |
| **Manual Browser Login**| `./main.py login --manual` | Opens visible browser window for manual authentication |
| **Logout** | `./main.py logout` | Clears local session cookies and metadata |

---

## 🧭 Agent Decision Tree

### 1. "Show my student profile" / "Check myUMBC"
1. Verify session: `./main.py status`.
2. If expired: run `./main.py login` (auto-extracts SMS 2FA code).
3. Run: `./main.py profile` (or `./main.py profile --json` if structuring data).
4. Report key sections: Identity, Academic Standing, Advisor, Balances, Course Activity, and Active Alerts.

### 2. "What's my Campus ID / username / Library barcode / email alias?"
1. Run `./main.py about`.
2. Extract Campus ID (e.g. `BH69617`), Username (`a484`), Library ID, and email addresses.

### 3. "Check my degree progress" / "How many credits do I have left?"
1. Run `./main.py degree`.
2. Report Major, Advisor(s), Progress %, and breakdown (Completed, Planned, Registered, Unplanned).
3. Provide clickable link to Degree Audit: `https://my.umbc.edu/go/degree-audit`.

### 4. "What is my GPA?" / "Check my grades"
1. Run `./main.py grades`.
2. Report Cumulative GPA and unofficial/official transcript links.

### 5. "How much do I owe?" / "Check my tuition and billing"
1. Run `./main.py billing`.
2. Report `Due Now` immediate balance, `Total Balance`, and residency classification (In-State vs Out-of-State).
3. If balance is due, provide payment portal link: `https://my.umbc.edu/go/payments-and-billing`.

### 6. "Check my Financial Aid" / "Am I meeting SAP?" / "Any financial To-Dos?"
1. Run `./main.py finaid`.
2. Report SAP Status (Compliant/Warning) and metrics table:
   - Cumulative GPA (Required vs Actual)
   - Progress Towards Degree (Required % vs Actual %)
   - Max Attempted Credits (Limit vs Actual)
3. Report any pending To-Dos and assigned Financial Aid Counselor.

### 7. "Do I have any holds or alerts?"
1. Run `./main.py notifs`.
2. Report any urgent alerts (e.g. Past Due Account, Parking Fines, FAFSA submission requirements).

### 8. "Find contact info for professor / staff member"
1. Run `./main.py search "<Name or Dept>"` (e.g. `./main.py search "Bill Ryan"`).
2. Report Name, Title, Department, Campus Email, Phone number, and Office location.

### 9. "What events are happening on campus?"
1. Run `./main.py events -n 10`.
2. Report event titles, date/time, location, and signup stats.

### 10. "Export all my records to JSON"
1. Run `./main.py all --json`.
2. Pipe or save to file for programmatic consumption.

---

## 🏗️ Architecture & Core Modules

```text
tools/myumbc-cli/
├── main.py                     # CLI dispatcher with argparse & --json support
├── requirements.txt            # Dependencies (beautifulsoup4, playwright, tabulate, rich)
├── config.json                 # Credentials & notification settings (gitignored)
├── .session/                   # Cookies & metadata cache (gitignored)
├── core/
│   ├── config.py               # Config loading & credential management
│   ├── session.py              # Sub-150ms HTTP probe, SSO login, & session lifecycle
│   ├── client.py               # High-speed HTTP client with headers & query routing
│   ├── output.py               # Clean terminal UI formatters & JSON dumpers
│   ├── sms_listener.py         # macOS Messages SQLite 2FA passcode extractor
│   └── parsers/                # Single-responsibility DOM extractors
│       ├── profile.py          # Dashboard overview parser
│       ├── about.py            # Personal & directory info parser
│       ├── degree.py           # Degree progress & requirements parser
│       ├── grades.py           # GPA & transcript link parser
│       ├── billing.py          # Due now & total balance parser
│       ├── financialaid.py     # SAP audit & To-Do parser
│       ├── registration.py     # Registration & schedule parser
│       ├── notifications.py    # Holds & feed announcement parser
│       ├── people.py           # Campus directory search parser
│       └── events.py           # Campus events parser
├── docs/
│   ├── CLI_REFERENCE.md        # Comprehensive CLI manual
│   └── adr/                    # Architecture Decision Records
└── tests/
    ├── test_parsers.py         # Parser unit tests
    └── test_session.py         # Session configuration tests
```

---

## ⚠️ Critical Rules for Agents

1. **HTTP Fastpath First**:
   - Never launch a Playwright browser for data queries. Every read command (`profile`, `about`, `degree`, `grades`, `billing`, `finaid`, `registration`, `notifs`, `search`, `events`, `status`) must execute over HTTP in `<150ms`.
2. **Session Verification**:
   - Use `./main.py status` or `quick_check_session_http()` for sub-120ms verification.
3. **Security & Credentials**:
   - Never commit `config.json` or `.session/` to Git. Keep credentials isolated in `config.json`.
4. **Skill Maintenance Discipline**:
   - Whenever modifying CLI commands, adding portal tabs, or changing parser models in `myumbc-cli`, **always update this `SKILL.md` and `docs/CLI_REFERENCE.md` in the same commit**.
