"""
Parser for myUMBC Profile Home (/profile)
Extracts summary overview, student identity, academic team, degree progress,
billing snapshot, registration, GPA, and alert badges.
"""

import re
from typing import Any, Dict
from bs4 import BeautifulSoup


def parse_profile_overview(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")

    data: Dict[str, Any] = {
        "student": {
            "name": "",
            "pronouns": "",
            "campus_id": "",
            "username": "",
            "major": "",
        },
        "advising": {
            "advisor": "",
            "advocate": "",
            "finaid_counselor": "",
        },
        "degree": {
            "progress_pct": "",
            "status": "",
            "breakdown": {},
        },
        "registration": {
            "term": "",
            "credits": "",
            "courses": [],
        },
        "grades": {
            "cumulative_gpa": "",
            "last_semester_gpa": "",
            "last_semester_name": "",
        },
        "billing": {
            "due_now": "",
            "total_balance": "",
            "residency_status": "",
        },
        "financial_aid": {
            "to_do_count": "",
            "unaccepted_awards": "",
            "counselor": "",
        },
        "blackboard": [],
        "retriever_card": {
            "balance": "",
        },
        "parking": {
            "citations": "",
            "permits": "",
        },
        "mail": {
            "unread_count": "",
            "recent_threads": [],
        },
        "alerts": [],
    }

    # 1. Page Title & Identity
    title_el = soup.find("title")
    if title_el:
        t_text = title_el.get_text(strip=True)
        m = re.search(r"^(.*?)\s*/\s*Profile", t_text)
        if m:
            data["student"]["name"] = m.group(1).strip()

    # User tray / Campus ID
    tray_user = soup.find(class_=lambda c: c and "ui-tray" in c)
    if tray_user:
        tray_text = tray_user.get_text(" ", strip=True)
        id_m = re.search(r"\b([A-Z]{2}\d{5})\b", tray_text)
        if id_m:
            data["student"]["campus_id"] = id_m.group(1)
        user_m = re.search(r"•\s*([a-z0-9]+)\b", tray_text)
        if user_m:
            data["student"]["username"] = user_m.group(1)

    # 2. Main Profile Cards
    cards = soup.find_all(class_=lambda c: c and "profile-home__card" in c)
    for card in cards:
        header_el = card.find(class_="profile-home__card-header")
        body_el = card.find(class_=lambda c: c and "profile-home__card-body" in c)
        if not header_el or not body_el:
            continue

        header_title = header_el.get_text(strip=True).lower()
        body_text = " ".join(body_el.get_text(" ", strip=True).split())

        # Academic Advisor
        if "advisor" in header_title:
            adv_match = re.search(r"Bill Ryan|([A-Z][a-z]+ [A-Z][a-z]+)\s+Contact Info", body_text)
            if adv_match:
                data["advising"]["advisor"] = adv_match.group(0).replace("Contact Info", "").strip()
            else:
                # Try finding name before 'Contact Info'
                c_idx = body_text.find("Contact Info")
                if c_idx != -1:
                    data["advising"]["advisor"] = body_text[:c_idx].split()[-2:]
                    data["advising"]["advisor"] = " ".join(data["advising"]["advisor"])

        # Academic Advocate
        elif "advocate" in header_title:
            adv_match = re.search(r"([A-Z][a-z]+ (?:[A-Z][a-z]+ )?[A-Z][a-z]+)\s+Get Help", body_text)
            if adv_match:
                data["advising"]["advocate"] = adv_match.group(1).strip()
            else:
                c_idx = body_text.find("Get Help")
                if c_idx != -1:
                    parts = body_text[:c_idx].strip().split()
                    data["advising"]["advocate"] = " ".join(parts[-3:])

        # Degree
        elif "degree" in header_title:
            pct_m = re.search(r"(\d+%\s*on track|\d+%)", body_text)
            if pct_m:
                data["degree"]["progress_pct"] = pct_m.group(1)
                data["degree"]["status"] = "On track" if "on track" in body_text.lower() else ""

            # Breakdown: Planned 15%, Registered 7%, Completed 39%, Unplanned 39%
            for b_match in re.finditer(r"(Completed|Registered|Planned|Unplanned)\s+(\d+%)", body_text, re.I):
                data["degree"]["breakdown"][b_match.group(1).capitalize()] = b_match.group(2)

        # Registration
        elif "registration" in header_title:
            term_m = re.search(r"(Fall|Spring|Summer|Winter)\s+(\d{4})\s+(\d+\s+credits)", body_text, re.I)
            if term_m:
                data["registration"]["term"] = f"{term_m.group(1)} {term_m.group(2)}"
                data["registration"]["credits"] = term_m.group(3)

            # Course list
            for c_match in re.finditer(r"([A-Z]{2,4}\s+\d{3}[A-Z]?)\s+([A-Za-z]+)\s+(\d+\.\d+\s*cr)", body_text):
                data["registration"]["courses"].append({
                    "course": c_match.group(1).strip(),
                    "type": c_match.group(2).strip(),
                    "credits": c_match.group(3).strip(),
                })

        # Grades
        elif "grades" in header_title:
            gpa_m = re.search(r"Cumulative GPA\s*([\d\.]+)", body_text)
            if gpa_m:
                data["grades"]["cumulative_gpa"] = gpa_m.group(1)
            last_m = re.search(r"Last Semester\s*\((.*?)\)\s*([\d\.]+)", body_text)
            if last_m:
                data["grades"]["last_semester_name"] = last_m.group(1)
                data["grades"]["last_semester_gpa"] = last_m.group(2)

        # Blackboard Activity
        elif "blackboard" in header_title:
            bb_items = card.find_all(class_=lambda c: c and ("ui-tray__bb-item" in c or "menu__item" in c))
            seen_bb = set()
            for item in bb_items:
                t = " ".join(item.get_text(" ", strip=True).split())
                m = re.match(r"([A-Z]{2,4}\s+\d{3}[A-Z]?)\s+(High|Good|Low|No activity)", t, re.I)
                if m:
                    c_code = m.group(1).strip()
                    if c_code not in seen_bb:
                        seen_bb.add(c_code)
                        data["blackboard"].append({
                            "course": c_code,
                            "standing": m.group(2),
                        })

        # Billing
        elif "billing" in header_title:
            due_m = re.search(r"Due Now\s+(\$[\d,\.]+)", body_text)
            if due_m:
                data["billing"]["due_now"] = due_m.group(1)
            tot_m = re.search(r"Total Balance\s+(\$[\d,\.]+)", body_text)
            if tot_m:
                data["billing"]["total_balance"] = tot_m.group(1)
            res_m = re.search(r"Residency Status\s*(?:\([^)]*\))?\s*([A-Za-z\-]+)", body_text)
            if res_m:
                data["billing"]["residency_status"] = res_m.group(1)

        # Financial Aid
        elif "financial aid" in header_title:
            todo_m = re.search(r"You have (\d+ To Do|\d+ To Dos|no To Dos)", body_text, re.I)
            if todo_m:
                data["financial_aid"]["to_do_count"] = todo_m.group(1)
            coun_m = re.search(r"Financial Aid Counselor\s+([A-Z][a-z]+ [A-Z][a-z]+)", body_text)
            if coun_m:
                data["financial_aid"]["counselor"] = coun_m.group(1)
                data["advising"]["finaid_counselor"] = coun_m.group(1)
            if "no unaccepted awards" in body_text.lower():
                data["financial_aid"]["unaccepted_awards"] = "None pending"

        # Retriever Card
        elif "retriever card" in header_title:
            bal_m = re.search(r"Retriever Dollars\s+(\$[\d,\.]+)", body_text)
            if bal_m:
                data["retriever_card"]["balance"] = bal_m.group(1)

        # Parking
        elif "parking" in header_title:
            cit_m = re.search(r"You have (\d+ citations?|no citations)", body_text, re.I)
            if cit_m:
                data["parking"]["citations"] = cit_m.group(1)
            perm_m = re.search(r"You have (no permits|[\d]+ permits)", body_text, re.I)
            if perm_m:
                data["parking"]["permits"] = perm_m.group(1)

    # 3. Alerts in Header / Tray
    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(" ", strip=True)
        if "notifications#" in href or ("notifications" in href and any(w in text.lower() for w in ["fine", "due", "fafsa", "alert"])):
            if text and text not in data["alerts"] and len(text) < 60:
                data["alerts"].append(text)

    # 4. Mail Preview
    mail_unread = soup.find(string=re.compile(r"(\d[\d,]*)\s+total unread", re.I))
    if mail_unread:
        m = re.search(r"([\d,]+)\s+total unread", str(mail_unread), re.I)
        if m:
            data["mail"]["unread_count"] = m.group(1)

    for mail_link in soup.find_all("a", href=lambda h: h and "mail.google.com" in h):
        t = mail_link.get_text(" ", strip=True).replace("(opens in new tab)", "").strip()
        if t and not t.lower().startswith("mail") and len(t) > 3:
            data["mail"]["recent_threads"].append(t)

    return data
