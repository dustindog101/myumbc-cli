"""
Parser for myUMBC Degree Progress (/profile/degree)
Extracts major, minor, academic advisors, progress percentage, and requirement categories.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_degree(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")
    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    data: Dict[str, Any] = {
        "major": "",
        "minor": "",
        "advisors": [],
        "progress_pct": "",
        "breakdown": {},
        "links": [],
    }

    # Major and Advisor from table or text
    table = soup.find("table")
    if table:
        for r in table.find_all("tr"):
            cells = [c.get_text(strip=True) for c in r.find_all(["td", "th"])]
            for cell in cells:
                if "Major" in cell:
                    data["major"] = cell.replace("Major", "").strip()
                elif "Advisor" in cell:
                    adv = cell.replace("Advisor", "").strip()
                    if adv and adv not in data["advisors"]:
                        data["advisors"].append(adv)

    if not data["major"]:
        maj_m = re.search(r"([A-Za-z\s]+(?:- B[A-Z]|BS|BA|Minor|Major))\s*Major", text)
        if maj_m:
            data["major"] = maj_m.group(1).strip()

    # Progress percentage
    pct_m = re.search(r"(\d+%\s*on track|\d+%)", text)
    if pct_m:
        data["progress_pct"] = pct_m.group(1)

    for b_match in re.finditer(r"(Completed|Registered|Planned|Unplanned)\s+(\d+%)", text, re.I):
        data["breakdown"][b_match.group(1).capitalize()] = b_match.group(2)

    # Links (Degree Audit, What-If, Degree Planner)
    seen_links = set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        t = a.get_text(" ", strip=True)
        if any(k in t.lower() for k in ["degree audit", "what-if", "degree planner", "transcript", "catalog"]):
            if (t, href) not in seen_links:
                seen_links.add((t, href))
                data["links"].append({"title": t, "url": href})

    return data
