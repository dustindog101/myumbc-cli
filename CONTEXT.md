# CONTEXT.md — myUMBC CLI Domain Model & Architecture

## System Overview

`myumbc-cli` is a high-speed, command-line interface for UMBC's student portal (**myUMBC** at `https://my.umbc.edu`).

It provides clean, structured, and scriptable access to essential university records, academic progress, financial billing, registration, degree audits, actionable alerts, campus directory, and events.

## Domain Model

### 1. Identity & Profile (`/profile`, `/profile/about`)
- **Student Identity**: Full Name, Preferred Name, Campus ID (e.g. `BH69617`), Username (`a484`), Library Barcode (`21429033567294`), Email aliases, Affiliations (Student, Undergraduate, Graduate, Employee).
- **Academic Support**: Assigned Academic Advisor(s), Academic Advocates, Departmental Contacts.
- **Mailbox Preview**: Google Mail unread counter and latest campus email thread titles with timestamps.

### 2. Degree & Progress (`/profile/degree`)
- **Degree Progress**: Overall progress percentage (e.g. `61%`), Degree Plan/Audit links.
- **Academic Program**: Major(s), Minor(s), Concentration/Track, Catalog Year.
- **Transfers & Prior Credit**: Transfer articulation summaries and credits applied.

### 3. Grades & Academic Standing (`/profile/grades`)
- **Grade Point Average**: Cumulative GPA, Term GPA, Total Enrolled/Earned Credits.
- **Academic History**: Term-by-term enrolled classes, letter grades, credit units, incomplete marks.
- **Transcript Links**: Official and Unofficial transcript accessors.

### 4. Billing & Student Accounts (`/profile/billing`)
- **Balances**: `Due Now` immediate balance, `Total Balance`, Payment due dates.
- **Residency**: Tuition classification (In-state / Out-of-state).
- **SBS Updates**: Billing activity alerts, payment plan details, 1098-T tax statements.

### 5. Financial Aid & SAP Audit (`/profile/financialaid`)
- **SAP Audit (Satisfactory Academic Progress)**: Cumulative GPA requirement vs actual, Completion rate percentage requirement vs actual.
- **Actionable To-Do Items**: Verification tasks, FAFSA submission status, required documents.
- **Awards & Scholarships**: Aid packages and award offer letters.

### 6. Registration & Schedules (`/profile/registration`)
- **Enrollment Windows**: Registration appointments, credit limits, schedule builder shortcuts.
- **Active Enrolled Courses**: Current semester class schedule, meeting times, locations.

### 7. Notifications & Alerts (`/profile/notifications`)
- **Urgent Alert Banners**: Parking fines, past-due financial holds, registration locks, FAFSA alerts.
- **Feed Items**: Group updates, academic advising announcements, campus news posts.

### 8. Campus Directory & Events (`/search/people`, `/events`)
- **Directory**: Name, campus email, phone number, title, department, office building/room.
- **Events Calendar**: Title, time, location, organizer, categories, description summary.

---

## Architectural Principles

1. **HTTP-First Fastpath (<150ms)**
   All authenticated queries execute via direct HTTP GET requests using cached session cookies and standard browser user-agent headers. No browser engine or tab is spawned during normal queries.

2. **Playwright SSO Login Fallback**
   When sessions expire or no cookies exist, the automated SSO engine uses Playwright to complete the SAML 2.0 / Shibboleth handshake, with real-time macOS Messages SMS 2FA extraction (or terminal / Telegram prompt), redirecting directly to `https://my.umbc.edu/profile` and saving the resulting session cookies.

3. **Steipete / imsg Clean CLI Experience**
   Subcommands are concise, intuitive, and predictable:
   - `myumbc` (overview dashboard)
   - `myumbc about`
   - `myumbc degree`
   - `myumbc grades`
   - `myumbc billing`
   - `myumbc finaid`
   - `myumbc registration`
   - `myumbc notifs`
   - `myumbc search <query>`
   - `myumbc events`
   - `myumbc all [--json]`
   - `myumbc status`
   - `myumbc login [--auto | --force]`
   - `myumbc logout`
