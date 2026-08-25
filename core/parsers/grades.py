"""
Parser for myUMBC Grades & Academic History (/profile/grades)
Extracts GPA summary, transcript links, transfer credit reports, and course grade history.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_grades(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")
    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    data: Dict[str, Any] = {
        "cumulative_gpa": "",
        "terms": [],
        "links": [],
    }

    # Cumulative GPA
    gpa_m = re.search(r"Cumulative GPA\s+([\d\.]+)", text)
    if gpa_m:
        data["cumulative_gpa"] = gpa_m.group(1)

    # Definition lists
    for dl in soup.find_all("dl"):
        dts = [dt.get_text(strip=True) for dt in dl.find_all("dt")]
        dds = [dd.get_text(strip=True) for dd in dl.find_all("dd")]
        for term, val in zip(dts, dds):
            if "Cumulative GPA" in term and not data["cumulative_gpa"]:
                data["cumulative_gpa"] = val

    # Relevant links
    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = a["href"]
        if any(k in t.lower() for k in ["transcript", "incomplete", "transfer credit", "grading method"]):
            data["links"].append({"title": t, "url": h})

    return data
