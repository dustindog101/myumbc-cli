# myUMBC CLI Reference Manual

Comprehensive reference for all `myumbc` CLI commands, arguments, and options.

---

## Global Options

- `--json`: Format and output stdout as valid JSON. Suppresses decorative banners and table borders.
- `-q`, `--quiet`: Minimize output messages to return codes and raw results.

---

## Commands

### `myumbc profile` (Default)
Displays the central student dashboard.
```bash
myumbc profile
myumbc profile --json
```

### `myumbc about`
Displays student records, campus identifiers, and email aliases.
```bash
myumbc about
myumbc about --json
```

### `myumbc degree`
Displays degree progress, major, minor, requirement breakdown, and audit links.
```bash
myumbc degree
myumbc degree --json
```

### `myumbc grades`
Displays cumulative GPA, academic standing, and transcript request portals.
```bash
myumbc grades
myumbc grades --json
```

### `myumbc billing`
Displays immediate Due Now charges, total account balance, tuition residency classification, and payment plan links.
```bash
myumbc billing
myumbc billing --json
```

### `myumbc finaid`
Displays Satisfactory Academic Progress (SAP) audit metrics (GPA & Completion Rate), counselor contact, and To-Do list.
```bash
myumbc finaid
myumbc finaid --json
```

### `myumbc registration`
Displays registration status and schedule builder shortcuts.
```bash
myumbc registration
myumbc registration --json
```

### `myumbc notifs` / `myumbc alerts`
Displays urgent holds, parking citations, and campus feed posts.
```bash
myumbc notifs -n 5
myumbc alerts --json
```

### `myumbc search <query>`
Queries the UMBC Campus Directory for faculty, staff, and students.
```bash
myumbc search "Ryan"
myumbc search "Information Systems" --json
```

### `myumbc events`
Lists upcoming campus events, workshops, fairs, and meetings.
```bash
myumbc events -n 10
myumbc events --json
```

### `myumbc all`
Concurrently fetches all 8 profile sections in parallel.
```bash
myumbc all
myumbc all --json
```

### `myumbc status` / `myumbc whoami`
Sub-150ms session validity check.
```bash
myumbc status
myumbc status --json
```

### `myumbc login`
Performs SSO authentication.
```bash
myumbc login          # Automated SSO with SMS 2FA
myumbc login --manual # Visible Chromium browser window
myumbc login --force  # Invalidate existing cookies and force fresh authentication
```

### `myumbc logout`
Clears local session cookies and metadata.
```bash
myumbc logout
```
