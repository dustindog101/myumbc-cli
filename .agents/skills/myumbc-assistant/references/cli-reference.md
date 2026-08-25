# myUMBC CLI Reference

## Available Commands

### Overview & Identity
- `./main.py profile [--json]`: Shows comprehensive student summary dashboard.
- `./main.py about [--json]`: Shows personal info, Campus ID, username, Library barcode, and email aliases.

### Academics
- `./main.py degree [--json]`: Shows degree progress %, major, minor, requirement categories, and advisor contacts.
- `./main.py grades [--json]`: Shows cumulative GPA and links to official/unofficial transcripts.
- `./main.py registration [--json]`: Shows course registration status and schedule builder shortcuts.

### Financials
- `./main.py billing [--json]`: Shows Due Now balance, Total Balance, residency status, and payment links.
- `./main.py finaid [--json]`: Shows Satisfactory Academic Progress (SAP) audit table and financial aid counselor.

### Campus Info & Feeds
- `./main.py notifs [-n LIMIT] [--json]`: Shows urgent alerts (holds, parking fines, FAFSA) and campus announcements.
- `./main.py search "<query>" [--json]`: Searches the UMBC campus directory for people.
- `./main.py events [-n LIMIT] [--json]`: Lists upcoming campus events, dates, locations, and descriptions.
- `./main.py all [--json]`: Concurrently fetches and aggregates all 8 tabs in parallel (<3.5s).

### Authentication & Session
- `./main.py status`: Sub-120ms HTTP session verification.
- `./main.py login [--manual] [--force]`: Automated SSO authentication with macOS SMS 2FA code extraction.
- `./main.py logout`: Clears saved session cookies.
