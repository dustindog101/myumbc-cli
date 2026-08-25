# myUMBC Portal Endpoints & URLs

## Direct HTTP Endpoints

| Portal Section | URL | Method | Auth Required |
|---|---|---|---|
| Profile Home | `https://my.umbc.edu/profile` | GET | Yes (`Cookie: _myumbc_session=...`) |
| Personal & About | `https://my.umbc.edu/profile/about` | GET | Yes |
| Degree Progress | `https://my.umbc.edu/profile/degree` | GET | Yes |
| Grades & GPA | `https://my.umbc.edu/profile/grades` | GET | Yes |
| Billing & SBS | `https://my.umbc.edu/profile/billing` | GET | Yes |
| Financial Aid & SAP | `https://my.umbc.edu/profile/financialaid` | GET | Yes |
| Course Registration | `https://my.umbc.edu/profile/registration` | GET | Yes |
| Notifications & Feeds | `https://my.umbc.edu/profile/notifications` | GET | Yes |
| Campus Directory | `https://my.umbc.edu/search/people?query=<query>` | GET | Optional / Enhanced with session |
| Campus Events | `https://my.umbc.edu/events` | GET | Optional / Enhanced with session |

## Important UMBC Go Shortcuts (`/go/...`)
- Degree Audit: `https://my.umbc.edu/go/degree-audit`
- Unofficial Transcript: `https://my.umbc.edu/go/transcript-unofficial`
- Official Transcript: `https://my.umbc.edu/go/transcript`
- Payments & Billing: `https://my.umbc.edu/go/payments-and-billing`
- Schedule Builder: `https://my.umbc.edu/go/schedule-builder`
- Financial Aid Accept/Decline: `https://my.umbc.edu/go/financialaid-accept-decline`
