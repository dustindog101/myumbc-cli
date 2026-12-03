"""
Parser for myUMBC Registration & Course Schedules (/profile/registration)
Extracts registration tools and schedule links.
"""

from typing import Any, Dict
from bs4 import BeautifulSoup


def parse_registration(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")

    data: Dict[str, Any] = {
        "status": None,
        "links": [],
    }

    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = a["href"]
        if any(k in t.lower() for k in ["schedule", "registration", "builder", "class search", "catalog", "enrollment"]):
            data["links"].append({"title": t, "url": h})

    return data
