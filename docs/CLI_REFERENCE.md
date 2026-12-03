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
Displays registration and Schedule Builder shortcuts. Enrollment eligibility is unknown because this page only supplies links.
```bash
myumbc registration
myumbc registration --json
```

### `myumbc schedule`
Read your PeopleSoft schedule by term. Each section shows whether you are enrolled or waitlisted, along with the instructor, class format, meeting times, and room. Waitlisted sections include your position when available. JSON includes meeting date ranges and excludes student identity fields.

```bash
myumbc schedule
myumbc schedule --terms
myumbc schedule --term "Spring 2027" --json
myumbc schedule --term 2272
```

With no term, the command picks the most recently started term in your schedule history. If all your terms are in the future, it picks the earliest one. You can request any term listed in `myumbc classes --terms`, including terms with an empty personal schedule.

The command uses saved myUMBC sign-in state first and can reuse valid UMBC single sign-on state from a sibling `blackboard-scraper` checkout. If UMBC requires interactive sign-in, run `myumbc login --manual --schedule` and retry.

### `myumbc classes`
Search UMBC’s public Schedule of Classes by subject, course code, keyword, or class number. No student session is required.

```bash
myumbc classes --terms
myumbc classes IS --term "Spring 2027" --open
myumbc classes "IS 410" --term 2272
myumbc classes "database" --career UGRD --open --json
myumbc classes --class-number 2142 --term 2272
```

The term defaults to the one UMBC selects in its public schedule. `--career` accepts `UGRD`, `GRAD`, `CNED`, or `all` (default). `--open` selects sections UMBC marks Open. The terminal groups sections by course and shows seats filled and class capacity. The result includes instructors, times, locations, instruction mode, seat counts, and waitlist counts. Reserved seats, combined sections, and registration restrictions can affect individual eligibility. JSON returns a `term` object, the `source` URL, and `sections` with UMBC’s published fields. An empty match returns an empty array.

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
myumbc login --manual --schedule # Sign in directly to PeopleSoft
myumbc login --force  # Invalidate existing cookies and force fresh authentication
```

### `myumbc logout`
Clears local session cookies and metadata.
```bash
myumbc logout
```
