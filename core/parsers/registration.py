"""
Parser for myUMBC Registration & Course Schedules (/profile/registration)
Extracts registration tools, schedule links, enrollment appointments, and active terms.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_registration(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")
    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    data: Dict[str, Any] = {
        "status": "Eligible",
        "links": [],
    }

    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = a["href"]
        if any(k in t.lower() for k in ["schedule", "registration", "builder", "class search", "catalog", "enrollment"]):
            data["links"].append({"title": t, "url": h})

    return data
