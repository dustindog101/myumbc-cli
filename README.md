# myUMBC CLI (`myumbc`)

A fast, clean, scriptable command-line interface for **myUMBC** (`https://my.umbc.edu`).

Built with a sub-150ms HTTP-first fastpath, automated SSO authentication with macOS Messages SMS 2FA extraction, rich terminal output, and full JSON export capabilities.

---

## Features

- ⚡ **Ultra-Fast HTTP Fastpath (<150ms)**: Reads all profile data over raw HTTP with cached session cookies with 0 browser overhead.
- 🔐 **Zero-Touch Automated SSO**: Automates UMBC Shibboleth SAML login with real-time macOS SMS 2FA passcode interception.
- 🎯 **Straightforward CLI Commands**: Modern, intuitive UX inspired by `imsg` and `steipete` utilities.
- 📊 **Complete Portal Coverage**:
  - `myumbc profile`: Identity, academic standing, advisor, advocate, account balance, active alerts, Google Mail count.
  - `myumbc about`: Personal & directory records, Campus ID, username, Library ID, email aliases.
  - `myumbc degree`: Progress percentage, major/minor, advisor contacts, degree audit shortcuts.
  - `myumbc grades`: Cumulative GPA and transcript accessors.
  - `myumbc billing`: Due Now balance, Total Balance, residency classification, SBS payment links.
  - `myumbc finaid`: Satisfactory Academic Progress (SAP) audit standards, To-Do list, counselor info.
  - `myumbc registration`: Registration and Schedule Builder shortcuts.
  - `myumbc schedule`: Your enrolled and waitlisted sections by term.
  - `myumbc classes <query>`: Public class search with meeting times, seats, and waitlists.
  - `myumbc notifs`: Urgent holds, parking fines, FAFSA alerts, and campus group feeds.
  - `myumbc search <query>`: UMBC Campus Directory search for students, faculty, and staff.
  - `myumbc events`: Upcoming campus events, workshops, fairs, and meeting times.
  - `myumbc all`: Concurrently fetch and aggregate the entire student portal.
- 💻 **Scriptable & JSON-Ready**: Append `--json` to any command for clean JSON output.

---

## Installation

```bash
# Clone the repository
git clone https://github.com/dustindog101/myumbc-cli.git
cd myumbc-cli

# Run the global installer
./install.sh

# (Optional) Install Playwright Chromium if using automated SSO browser fallback
playwright install chromium
```

---

## Quickstart

```bash
# Check session status / whoami
myumbc status

# View student profile overview
myumbc profile

# View degree progress
myumbc degree

# View billing balance & due now
myumbc billing

# Search campus directory
myumbc search "Ryan"

# Read your current schedule and your Spring 2027 selections
myumbc schedule
myumbc schedule --term "Spring 2027" --json

# See open Spring 2027 Information Systems sections (no student login needed)
myumbc classes IS --term "Spring 2027" --open

# View upcoming campus events
myumbc events

# Export complete student record as JSON
myumbc all --json
```

---

## Commands Reference

| Command | Description |
|---|---|
| `myumbc` or `myumbc profile` | Display full student profile dashboard |
| `myumbc about` | Display personal info, Campus ID, username, & email aliases |
| `myumbc degree` | Display degree progress %, major/minor, & advisors |
| `myumbc grades` | Display cumulative GPA and transcript links |
| `myumbc billing` | Display Due Now, Total Balance, & SBS links |
| `myumbc finaid` | Display Financial Aid & SAP status standards |
| `myumbc registration` | Display registration and Schedule Builder shortcuts |
| `myumbc schedule` | View your enrolled and waitlisted sections by term |
| `myumbc classes <query>` | Search public sections by subject, course code, or keyword |
| `myumbc notifs` / `myumbc alerts` | Display urgent alerts & announcements (`-n LIMIT`) |
| `myumbc search <query>` | Search campus directory for people |
| `myumbc events` | List upcoming campus events & workshops (`-n LIMIT`) |
| `myumbc all` | Concurrently fetch and aggregate all tabs (`--json`) |
| `myumbc status` / `whoami` | Check session health & user identity |
| `myumbc login` | Authenticate via SSO (`--auto`, `--manual`, `--force`) |
| `myumbc logout` | Clear session cookies |

---

## Configuration (`config.json`)

```json
{
  "auto_login": {
    "username": "BH69617",
    "password": ""
  },
  "telegram": {
    "enabled": false,
    "bot_token": "",
    "admin_chat_id": null
  },
  "default_view": "profile",
  "timeout_seconds": 10
}
```

---

## License

MIT
