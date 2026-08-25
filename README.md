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
  - `myumbc registration`: Enrollment status and schedule builder shortcuts.
  - `myumbc notifs`: Urgent holds, parking fines, FAFSA alerts, and campus group feeds.
  - `myumbc search <query>`: UMBC Campus Directory search for students, faculty, and staff.
  - `myumbc events`: Upcoming campus events, workshops, fairs, and meeting times.
  - `myumbc all`: Concurrently fetch and aggregate the entire student portal.
- 💻 **Scriptable & JSON-Ready**: Append `--json` to any command for clean JSON output.

---

## Installation

```bash
# Clone or navigate to the repository
cd "/Users/king/Desktop/school files/tools/myumbc-cli"

# Install requirements
pip install -r requirements.txt

# (Optional) Install Playwright Chromium if using automated SSO browser fallback
playwright install chromium
```

---

## Quickstart

```bash
# Check session status / whoami
./main.py status

# View student profile overview
./main.py profile

# View degree progress
./main.py degree

# View billing balance & due now
./main.py billing

# Search campus directory
./main.py search "Ryan"

# View upcoming campus events
./main.py events

# Export complete student record as JSON
./main.py all --json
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
| `myumbc registration` | Display enrollment status & schedule builder |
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
