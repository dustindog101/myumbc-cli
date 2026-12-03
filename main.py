#!/usr/bin/env python3
"""
myUMBC CLI — High-Speed Command-Line Interface for myUMBC
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.resolve()))

from core.client import MyUMBCClient
from core.output import (
    print_about,
    print_billing,
    print_classes,
    print_degree,
    print_events,
    print_financial_aid,
    print_grades,
    print_json,
    print_notifications,
    print_people_search,
    print_profile_overview,
    print_registration,
)
from core.parsers import (
    parse_about,
    parse_billing,
    parse_degree,
    parse_events,
    parse_financial_aid,
    parse_grades,
    parse_notifications,
    parse_people_search,
    parse_profile_overview,
    parse_registration,
)
from core.schedule import PUBLIC_SCHEDULE, ScheduleClient
from core.student_schedule import ScheduleLoginRequired, StudentScheduleClient
from core.session import (
    check_session,
    login_auto,
    login_manual,
    logout,
    quick_check_session_http,
    require_session,
)


def cmd_profile(client: MyUMBCClient, as_json: bool):
    html = client.get_profile()
    data = parse_profile_overview(html)
    print_profile_overview(data, as_json=as_json)


def cmd_about(client: MyUMBCClient, as_json: bool):
    html = client.get_about()
    data = parse_about(html)
    print_about(data, as_json=as_json)


def cmd_degree(client: MyUMBCClient, as_json: bool):
    html = client.get_degree()
    data = parse_degree(html)
    print_degree(data, as_json=as_json)


def cmd_grades(client: MyUMBCClient, as_json: bool):
    html = client.get_grades()
    data = parse_grades(html)
    print_grades(data, as_json=as_json)


def cmd_billing(client: MyUMBCClient, as_json: bool):
    html = client.get_billing()
    data = parse_billing(html)
    print_billing(data, as_json=as_json)


def cmd_finaid(client: MyUMBCClient, as_json: bool):
    html = client.get_financial_aid()
    data = parse_financial_aid(html)
    print_financial_aid(data, as_json=as_json)


def cmd_registration(client: MyUMBCClient, as_json: bool):
    html = client.get_registration()
    data = parse_registration(html)
    print_registration(data, as_json=as_json)


def cmd_notifs(client: MyUMBCClient, as_json: bool, limit: int = 15):
    html = client.get_notifications()
    data = parse_notifications(html)
    print_notifications(data, as_json=as_json, limit=limit)


def cmd_search(client: MyUMBCClient, query: str, as_json: bool):
    html = client.search_people(query)
    results = parse_people_search(html)
    print_people_search(results, query, as_json=as_json)


def cmd_events(client: MyUMBCClient, as_json: bool, limit: int = 20):
    html = client.get_events()
    events = parse_events(html)
    print_events(events, as_json=as_json, limit=limit)


def cmd_all(client: MyUMBCClient, as_json: bool):
    import concurrent.futures

    if not as_json:
        print("⏳ Fetching complete student record across all myUMBC tabs...")

    tasks = {
        "profile": (client.get_profile, parse_profile_overview),
        "about": (client.get_about, parse_about),
        "degree": (client.get_degree, parse_degree),
        "grades": (client.get_grades, parse_grades),
        "billing": (client.get_billing, parse_billing),
        "financial_aid": (client.get_financial_aid, parse_financial_aid),
        "registration": (client.get_registration, parse_registration),
        "notifications": (client.get_notifications, parse_notifications),
    }

    aggregated = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        future_map = {
            executor.submit(lambda f=fetch_fn, p=parse_fn: p(f())): key
            for key, (fetch_fn, parse_fn) in tasks.items()
        }
        for future in concurrent.futures.as_completed(future_map):
            key = future_map[future]
            try:
                aggregated[key] = future.result()
            except Exception as e:
                aggregated[key] = {"error": str(e)}

    if as_json:
        print_json(aggregated)
    else:
        if "profile" in aggregated:
            print_profile_overview(aggregated["profile"])
        if "about" in aggregated:
            print_about(aggregated["about"])
        if "degree" in aggregated:
            print_degree(aggregated["degree"])
        if "grades" in aggregated:
            print_grades(aggregated["grades"])
        if "billing" in aggregated:
            print_billing(aggregated["billing"])
        if "financial_aid" in aggregated:
            print_financial_aid(aggregated["financial_aid"])
        if "registration" in aggregated:
            print_registration(aggregated["registration"])
        if "notifications" in aggregated:
            print_notifications(aggregated["notifications"], limit=5)


def main():
    common_parser = argparse.ArgumentParser(add_help=False)
    common_parser.add_argument("--json", action="store_true", help="Output result as formatted JSON")
    common_parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode")

    parser = argparse.ArgumentParser(
        prog="myumbc",
        description="myUMBC CLI — Fast, clean command-line access to myUMBC records and services.",
        parents=[common_parser],
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # profile / default
    subparsers.add_parser("profile", parents=[common_parser], help="Show student profile overview & summary")

    # about
    subparsers.add_parser("about", parents=[common_parser], help="Show identity, Campus ID, username, & emails")

    # degree
    subparsers.add_parser("degree", parents=[common_parser], help="Show degree progress percentage, major, & advisors")

    # grades
    subparsers.add_parser("grades", parents=[common_parser], help="Show cumulative GPA & transcript links")

    # billing
    subparsers.add_parser("billing", parents=[common_parser], help="Show Due Now balance, Total balance, & SBS links")

    # finaid
    subparsers.add_parser("finaid", parents=[common_parser], help="Show Financial Aid & SAP status audit")

    # registration
    subparsers.add_parser("registration", parents=[common_parser], help="Show registration links & schedule builder")

    classes_p = subparsers.add_parser(
        "classes", parents=[common_parser], help="Search UMBC's public Schedule of Classes"
    )
    criteria = classes_p.add_mutually_exclusive_group(required=True)
    criteria.add_argument("query", nargs="?", help="Subject, course code, or keyword")
    criteria.add_argument("--class-number", type=int, help="PeopleSoft class number")
    criteria.add_argument("--terms", action="store_true", help="List published terms")
    classes_p.add_argument("--term", help='Term name or code (e.g. "Spring 2027" or 2272)')
    classes_p.add_argument("--career", choices=["UGRD", "GRAD", "CNED", "all"], default="all")
    classes_p.add_argument("--open", action="store_true", help="Only sections UMBC marks Open")

    schedule_p = subparsers.add_parser(
        "schedule", parents=[common_parser], help="Show your enrolled and waitlisted sections"
    )
    term_options = schedule_p.add_mutually_exclusive_group()
    term_options.add_argument("--term", help='Term name or code (e.g. "Spring 2027" or 2272)')
    term_options.add_argument("--terms", action="store_true", help="List terms in your schedule history")

    # notifs / alerts
    notif_p = subparsers.add_parser("notifs", aliases=["alerts"], parents=[common_parser], help="Show urgent alerts & announcements")
    notif_p.add_argument("-n", "--limit", type=int, default=15, help="Max posts to show")

    # search
    search_p = subparsers.add_parser("search", parents=[common_parser], help="Search UMBC directory for people")
    search_p.add_argument("query", help="Name, campus ID, or department to search")

    # events
    events_p = subparsers.add_parser("events", parents=[common_parser], help="List upcoming campus events & workshops")
    events_p.add_argument("-n", "--limit", type=int, default=20, help="Max events to show")

    # all
    subparsers.add_parser("all", parents=[common_parser], help="Fetch and aggregate all profile tabs")

    # status / whoami
    subparsers.add_parser("status", aliases=["whoami", "check-session"], parents=[common_parser], help="Check session status")

    # login
    login_p = subparsers.add_parser("login", parents=[common_parser], help="Authenticate with myUMBC")
    login_p.add_argument("--auto", action="store_true", default=True, help="Automated SSO login (default)")
    login_p.add_argument("--manual", action="store_true", help="Open visible browser window")
    login_p.add_argument("--schedule", action="store_true", help="Sign in to PeopleSoft with --manual")
    login_p.add_argument("--force", action="store_true", help="Force fresh re-login")

    # logout
    subparsers.add_parser("logout", parents=[common_parser], help="Clear saved session cookies")

    args = parser.parse_args()

    # Default command is 'profile' if no command specified
    cmd = args.command or "profile"

    if cmd == "classes":
        if args.query is not None and not args.query.strip():
            classes_p.error("enter a subject, course code, or keyword")
        if args.class_number is not None and args.class_number < 1:
            classes_p.error("--class-number must be positive")
        try:
            schedule = ScheduleClient()
            if args.terms:
                if args.json:
                    print_json({"default_term": schedule.default_term, "terms": schedule.terms})
                else:
                    for term in schedule.terms:
                        marker = " (default)" if term["code"] == schedule.default_term else ""
                        print(f"{term['code']}  {term['name']}{marker}")
            else:
                term = schedule.resolve_term(args.term)
                sections = schedule.search(
                    (args.query or "").strip(), term, "" if args.career == "all" else args.career,
                    args.open, args.class_number,
                )
                print_classes({"term": term, "source": PUBLIC_SCHEDULE, "sections": sections}, args.json)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"Class search failed: {error}", file=sys.stderr)
            sys.exit(1)
        return

    if cmd == "schedule":
        try:
            student = StudentScheduleClient()
            if args.terms:
                terms = [{"code": term["strm"], "name": term["descr"]} for term in student.terms]
                if args.json:
                    print_json({"terms": terms})
                else:
                    for term in terms:
                        print(f"{term['code']}  {term['name']}")
            else:
                print_classes(student.schedule(args.term), args.json, personal=True)
        except ScheduleLoginRequired:
            print("Sign in with 'myumbc login --manual --schedule', then retry 'myumbc schedule'.", file=sys.stderr)
            sys.exit(1)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            print(f"Could not read your schedule: {error}", file=sys.stderr)
            sys.exit(1)
        return

    # Commands that do not require an active session upfront
    if cmd == "logout":
        logout()
        return

    if cmd in ("status", "whoami", "check-session"):
        check_session(quiet=args.quiet, as_json=args.json)
        return

    if cmd == "login":
        if args.schedule and not args.manual:
            login_p.error("--schedule requires --manual")
        if args.manual:
            if login_manual(force=args.force, schedule=args.schedule) is False:
                sys.exit(1)
        else:
            login_auto(headless=True, force=args.force)
        return

    # All data fetching commands require an active session
    if not require_session():
        sys.exit(1)

    client = MyUMBCClient()

    try:
        if cmd == "profile":
            cmd_profile(client, as_json=args.json)
        elif cmd == "about":
            cmd_about(client, as_json=args.json)
        elif cmd == "degree":
            cmd_degree(client, as_json=args.json)
        elif cmd == "grades":
            cmd_grades(client, as_json=args.json)
        elif cmd == "billing":
            cmd_billing(client, as_json=args.json)
        elif cmd == "finaid":
            cmd_finaid(client, as_json=args.json)
        elif cmd == "registration":
            cmd_registration(client, as_json=args.json)
        elif cmd in ("notifs", "alerts"):
            limit = getattr(args, "limit", 15)
            cmd_notifs(client, as_json=args.json, limit=limit)
        elif cmd == "search":
            cmd_search(client, args.query, as_json=args.json)
        elif cmd == "events":
            limit = getattr(args, "limit", 20)
            cmd_events(client, as_json=args.json, limit=limit)
        elif cmd == "all":
            cmd_all(client, as_json=args.json)
        else:
            parser.print_help()
    except Exception as e:
        print(f"\n❌ Error executing '{cmd}': {e}")
        if "--debug" in sys.argv:
            raise
        sys.exit(1)


if __name__ == "__main__":
    main()
