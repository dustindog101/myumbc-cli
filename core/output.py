"""
Clean & Modern Terminal UI Formatters (steipete / imsg CLI style)
Provides high-contrast terminal tables, summary cards, and clean JSON formatting.
"""

import json
import re
import sys
from typing import Any, Dict, List

# ANSI Colors
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
RESET = "\033[0m"

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"

BG_RED = "\033[41m\033[37m"
BG_GREEN = "\033[42m\033[30m"
BG_YELLOW = "\033[43m\033[30m"
BG_BLUE = "\033[44m\033[37m"


def _banner(title: str, subtitle: str = ""):
    print(f"\n{BOLD}{CYAN}══ {title} {RESET}{DIM}{subtitle}{RESET}")


def _badge(text: str, color_fn=GREEN) -> str:
    return f"{color_fn}{BOLD}[{text}]{RESET}"


def _format_url(url: str) -> str:
    if not url:
        return ""
    if url.startswith("http://") or url.startswith("https://"):
        return url
    if url.startswith("/"):
        return f"https://my.umbc.edu{url}"
    return f"https://my.umbc.edu/{url}"


def _kv(label: str, value: Any, indent: int = 2):
    pad = " " * indent
    if value is None or value == "":
        val_str = f"{DIM}—{RESET}"
    else:
        val_str = f"{BOLD}{value}{RESET}"
    print(f"{pad}{DIM}{label:<22}{RESET} {val_str}")


def print_json(data: Any):
    """Clean formatted JSON dump."""
    print(json.dumps(data, indent=2, ensure_ascii=False))


def print_profile_overview(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    st = data.get("student", {})
    adv = data.get("advising", {})
    deg = data.get("degree", {})
    bill = data.get("billing", {})
    grd = data.get("grades", {})
    fa = data.get("financial_aid", {})
    mail = data.get("mail", {})

    _banner("myUMBC Student Profile", f"{st.get('name', 'Student')} ({st.get('campus_id', '')})")

    # Identity Section
    print(f"\n{BOLD}👤 Identity{RESET}")
    _kv("Student Name", st.get("name"))
    _kv("Campus ID", st.get("campus_id"))
    _kv("Username", st.get("username"))

    # Academic & Advising
    print(f"\n{BOLD}🎓 Academic Standing & Advising{RESET}")
    _kv("Academic Advisor", adv.get("advisor"))
    _kv("Academic Advocate", adv.get("advocate"))
    _kv("Financial Counselor", adv.get("finaid_counselor"))
    _kv("Cumulative GPA", grd.get("cumulative_gpa"))
    _kv("Degree Progress", deg.get("progress_pct"))

    if deg.get("breakdown"):
        parts = [f"{k}: {v}" for k, v in deg.get("breakdown", {}).items()]
        _kv("Degree Breakdown", ", ".join(parts))

    # Billing & Financial
    print(f"\n{BOLD}💳 Financial & Billing{RESET}")
    due = bill.get("due_now")
    due_colored = f"{RED}{BOLD}{due}{RESET}" if due and due != "$0.00" else f"{GREEN}{due}{RESET}"
    _kv("Due Now", due_colored)
    _kv("Total Balance", bill.get("total_balance"))
    _kv("Residency", bill.get("residency_status"))
    _kv("Financial Aid To-Dos", fa.get("to_do_count") or "None")

    # Active Course Standing
    bb = data.get("blackboard", [])
    if bb:
        print(f"\n{BOLD}📚 Course Activity (Blackboard){RESET}")
        for item in bb:
            standing = item.get("standing", "")
            if standing.lower() == "high":
                badge = f"{GREEN}● High{RESET}"
            elif standing.lower() == "good":
                badge = f"{CYAN}● Good{RESET}"
            elif standing.lower() == "low":
                badge = f"{RED}● Low{RESET}"
            else:
                badge = f"{DIM}○ {standing}{RESET}"
            print(f"  • {BOLD}{item.get('course'):<14}{RESET} {badge}")

    # Alerts & Notifications
    alerts = data.get("alerts", [])
    if alerts:
        print(f"\n{BOLD}{YELLOW}⚠️  Active Alerts ({len(alerts)}){RESET}")
        for a in alerts:
            print(f"  {YELLOW}•{RESET} {a}")

    # Mailbox
    if mail.get("unread_count"):
        print(f"\n{BOLD}📬 Google Mail ({mail.get('unread_count')} unread){RESET}")
        for thread in mail.get("recent_threads", [])[:3]:
            print(f"  • {DIM}{thread}{RESET}")

    print()


def print_about(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Identity & Directory Info", data.get("name", ""))
    _kv("Full Name", data.get("name"))
    _kv("Campus ID", data.get("campus_id"))
    _kv("Username", data.get("username"))
    _kv("Library ID / Barcode", data.get("library_id"))
    _kv("Primary Email", data.get("primary_email"))
    if data.get("email_aliases"):
        _kv("Email Aliases", ", ".join(data.get("email_aliases")))
    _kv("Directory Verification", data.get("verification_status"))
    print()


def print_degree(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Degree Progress & Academic Program")
    _kv("Major", data.get("major"))
    if data.get("minor"):
        _kv("Minor", data.get("minor"))
    _kv("Advisors", ", ".join(data.get("advisors", [])) or "None assigned")
    _kv("Progress", data.get("progress_pct"))

    if data.get("breakdown"):
        print(f"\n  {BOLD}Requirement Breakdown:{RESET}")
        for cat, pct in data.get("breakdown", {}).items():
            print(f"    • {cat:<14} {BOLD}{pct}{RESET}")

    if data.get("links"):
        print(f"\n  {BOLD}Degree Tools & Audits:{RESET}")
        seen_links = set()
        for l in data.get("links", []):
            url = _format_url(l.get("url", ""))
            title = l.get("title", "").strip()
            if title and url and (title, url) not in seen_links:
                seen_links.add((title, url))
                print(f"    🔗 {title:<26} {DIM}{url}{RESET}")
    print()


def print_grades(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Grades & Academic History")
    _kv("Cumulative GPA", f"{BOLD}{data.get('cumulative_gpa')}{RESET}")

    if data.get("links"):
        print(f"\n  {BOLD}Transcript & Grade Tools:{RESET}")
        seen_links = set()
        for l in data.get("links", []):
            url = _format_url(l.get("url", ""))
            title = l.get("title", "").strip()
            if title and url and (title, url) not in seen_links:
                seen_links.add((title, url))
                print(f"    🔗 {title:<26} {DIM}{url}{RESET}")
    print()


def print_billing(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Billing & Student Business Services")
    due = data.get("due_now")
    due_colored = f"{RED}{BOLD}{due}{RESET}" if due and due != "$0.00" else f"{GREEN}{due}{RESET}"
    _kv("Due Now", due_colored)
    _kv("Total Balance", data.get("total_balance"))
    _kv("Residency Classification", data.get("residency_status"))

    if data.get("links"):
        print(f"\n  {BOLD}SBS Portals & Links:{RESET}")
        seen_links = set()
        for l in data.get("links", []):
            url = _format_url(l.get("url", ""))
            title = l.get("title", "").strip()
            if title and url and (title, url) not in seen_links:
                seen_links.add((title, url))
                print(f"    🔗 {title:<24} {DIM}{url}{RESET}")
    print()


def print_financial_aid(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Financial Aid & SAP Audit")
    _kv("SAP Status", f"{GREEN}{BOLD}{data.get('sap_status')}{RESET}")
    _kv("Counselor", data.get("counselor"))
    _kv("Actionable To-Dos", data.get("to_do_count") or "None")

    metrics = data.get("sap_metrics", [])
    if metrics:
        print(f"\n  {BOLD}Satisfactory Academic Progress (SAP) Standards:{RESET}")
        print(f"    {DIM}{'Standard':<30} {'Required':<12} {'Current':<12}{RESET}")
        print(f"    {DIM}{'─'*30} {'─'*12} {'─'*12}{RESET}")
        for m in metrics:
            print(f"    {m.get('metric'):<30} {m.get('required'):<12} {BOLD}{GREEN}{m.get('current'):<12}{RESET}")

    if data.get("links"):
        print(f"\n  {BOLD}Financial Aid Services:{RESET}")
        seen_links = set()
        for l in data.get("links", []):
            url = _format_url(l.get("url", ""))
            title = l.get("title", "").strip()
            if title and url and (title, url) not in seen_links:
                seen_links.add((title, url))
                print(f"    🔗 {title:<26} {DIM}{url}{RESET}")
    print()


def print_registration(data: Dict[str, Any], as_json: bool = False):
    if as_json:
        return print_json(data)

    _banner("Registration & Class Enrollment")
    _kv("Enrollment Eligibility", data.get("status") or "Unknown")

    if data.get("links"):
        print(f"\n  {BOLD}Registration Shortcuts:{RESET}")
        seen_links = set()
        for l in data.get("links", []):
            url = _format_url(l.get("url", ""))
            title = l.get("title", "").strip()
            if title and url and (title, url) not in seen_links:
                seen_links.add((title, url))
                print(f"    🔗 {title:<30} {DIM}{url}{RESET}")
    print()


def _meeting_time(value: str) -> str:
    if not value or value in ("TBA", "-"):
        return ""
    return value[:5].replace(".", ":")


def print_classes(data: Dict[str, Any], as_json: bool = False, personal: bool = False):
    if as_json:
        return print_json(data)

    sections = data["sections"]
    if not sections:
        message = "No enrolled or waitlisted sections" if personal else "No matching sections"
        print(f"{data['term']['name']} · {message}")
        return
    print(f"{data['term']['name']} · {len(sections)} {'section' if len(sections) == 1 else 'sections'}")
    previous_course = None
    for section in sections:
        code = f"{section['subject']} {section['catalog_nbr']}"
        title = section.get("topic") or section["descr"]
        if (code, title) != previous_course:
            print(f"\n{code} · {title}")
            previous_course = (code, title)
        if personal:
            status = section["status"]
            if section.get("waitlist_position"):
                status += f" (position {section['waitlist_position']})"
        else:
            status = f"{section['enrl_stat_descr']} · {section['enrollment_total']}/{section['class_capacity']} filled"
            if section["enrl_stat"] == "O":
                status += f" · {section['enrollment_available']} open"
            if section["wait_tot"] or section["enrl_stat"] == "W":
                status += f" · waitlist {section['wait_tot']}/{section['wait_cap']}"
            if section.get("reserve_caps"):
                status += " · reserved seats"
        instructors = ", ".join(person["name"] for person in section["instructors"] if person["name"])
        mode = section["instruction_mode_descr"] or "Mode TBA"
        print(f"  {section['class_section']} {section['component']} #{section['class_nbr']} · "
              f"{status} · {mode} · {instructors or 'Instructor TBA'}")
        lines = []
        for meeting in section["meetings"]:
            start, end = (_meeting_time(meeting[field]) for field in ("start_time", "end_time"))
            time_range = f"{start}–{end}" if start and end else start or end
            line = " · ".join(filter(None, [" ".join(re.findall(r"[A-Z][a-z]?", meeting["days"])),
                                            time_range, meeting["facility_descr"]]))
            if line:
                lines.append(line)
        for line in dict.fromkeys(lines or ["Meeting time TBA"]):
            print(f"    {line}")


def print_notifications(data: Dict[str, Any], as_json: bool = False, limit: int = 10):
    if as_json:
        return print_json(data)

    alerts = data.get("alerts", [])
    posts = data.get("posts", [])

    _banner(f"Alerts & Notifications ({len(alerts)} alerts, {len(posts)} posts)")

    if alerts:
        print(f"\n{BOLD}{YELLOW}⚠️  Urgent Alerts & Holds:{RESET}")
        for a in alerts:
            print(f"  {YELLOW}•{RESET} {BOLD}{a.get('title')}{RESET}")
            if a.get("details"):
                print(f"    {DIM}{a.get('details')}{RESET}")

    if posts:
        print(f"\n{BOLD}📢 Campus Feed & Group Announcements:{RESET}")
        for p in posts[:limit]:
            time_str = f" ({p.get('time')})" if p.get('time') else ""
            author_group = f" — {p.get('author')}" if p.get('author') else ""
            if p.get('group'):
                author_group += f" in [{p.get('group')}]"
            print(f"  • {BOLD}{p.get('title')}{RESET}{DIM}{time_str}{author_group}{RESET}")
            if p.get('summary'):
                print(f"    {p.get('summary')}")
    print()


def print_people_search(results: List[Dict[str, Any]], query: str, as_json: bool = False):
    if as_json:
        return print_json(results)

    _banner(f"Directory Search for '{query}'", f"({len(results)} matches)")
    if not results:
        print(f"  {DIM}No people found matching '{query}'.{RESET}\n")
        return

    for p in results:
        pronouns = f" {DIM}{p.get('pronouns')}{RESET}" if p.get("pronouns") else ""
        print(f"\n  👤 {BOLD}{p.get('name')}{RESET}{pronouns}")
        if p.get("title_dept"):
            print(f"     {DIM}{p.get('title_dept')}{RESET}")
        if p.get("email"):
            print(f"     📧 {CYAN}{p.get('email')}{RESET}")
        if p.get("phone"):
            print(f"     📞 {p.get('phone')}")
        if p.get("office"):
            print(f"     📍 {p.get('office')}")
    print()


def print_events(events: List[Dict[str, Any]], as_json: bool = False, limit: int = 15):
    if as_json:
        return print_json(events)

    _banner(f"Campus Events", f"({len(events)} upcoming)")
    if not events:
        print(f"  {DIM}No campus events found.{RESET}\n")
        return

    for ev in events[:limit]:
        time_badge = f"{CYAN}{BOLD}{ev.get('time')}{RESET}" if ev.get("time") else ""
        loc = f" 📍 {ev.get('location')}" if ev.get("location") else ""
        stats = f" {DIM}({ev.get('stats')}){RESET}" if ev.get("stats") else ""
        print(f"  • {time_badge} {BOLD}{ev.get('title')}{RESET}{loc}{stats}")
    print()
