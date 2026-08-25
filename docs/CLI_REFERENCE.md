# myUMBC CLI Reference Manual

Comprehensive reference for all CLI commands, arguments, and environment flags.

---

## Global Options

- `--json`: Format and output stdout as valid JSON. Suppresses decorative banners and table borders.
- `-q`, `--quiet`: Minimize output messages to return codes and raw results.

---

## Commands

### `myumbc profile` (Default)
Displays the central student dashboard.
```bash
./main.py profile
./main.py profile --json
```

### `myumbc about`
Displays student records, campus identifiers, and email aliases.
```bash
./main.py about
./main.py about --json
```

### `myumbc degree`
Displays degree progress, major, minor, requirement breakdown, and audit links.
```bash
./main.py degree
./main.py degree --json
```

### `myumbc grades`
Displays cumulative GPA, academic standing, and transcript request portals.
```bash
./main.py grades
./main.py grades --json
```

### `myumbc billing`
Displays immediate Due Now charges, total account balance, tuition residency classification, and payment plan links.
```bash
./main.py billing
./main.py billing --json
```

### `myumbc finaid`
Displays Satisfactory Academic Progress (SAP) audit metrics (GPA & Completion Rate), counselor contact, and To-Do list.
```bash
./main.py finaid
./main.py finaid --json
```

### `myumbc registration`
Displays registration status and schedule builder shortcuts.
```bash
./main.py registration
./main.py registration --json
```

### `myumbc notifs` / `myumbc alerts`
Displays urgent holds, parking citations, and campus feed posts.
```bash
./main.py notifs -n 5
./main.py alerts --json
```

### `myumbc search <query>`
Queries the UMBC Campus Directory for faculty, staff, and students.
```bash
./main.py search "Ryan"
./main.py search "Information Systems" --json
```

### `myumbc events`
Lists upcoming campus events, workshops, fairs, and meetings.
```bash
./main.py events -n 10
./main.py events --json
```

### `myumbc all`
Concurrently fetches all 8 profile sections in parallel.
```bash
./main.py all
./main.py all --json
```

### `myumbc status` / `myumbc whoami`
Sub-150ms session validity check.
```bash
./main.py status
./main.py status --json
```

### `myumbc login`
Performs SSO authentication.
```bash
./main.py login          # Automated SSO with SMS 2FA
./main.py login --manual # Visible Chromium browser window
./main.py login --force  # Invalidate existing cookies and force fresh authentication
```

### `myumbc logout`
Clears local session cookies and metadata.
```bash
./main.py logout
```
