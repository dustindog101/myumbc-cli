"""
Parser for myUMBC Financial Aid & SAP Status (/profile/financialaid)
Extracts Satisfactory Academic Progress (SAP) audit metrics, To-Do requirements, and counselor contacts.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_financial_aid(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")
    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    data: Dict[str, Any] = {
        "sap_status": "Compliant",
        "sap_metrics": [],
        "to_dos": [],
        "to_do_count": "",
        "counselor": "",
        "links": [],
    }

    # SAP table extraction
    tables = soup.find_all("table")
    for t in tables:
        rows = t.find_all("tr")
        for r in rows:
            cells = [c.get_text(strip=True) for c in r.find_all("td")]
            if len(cells) >= 3 and cells[0] and cells[0].lower() not in ("metric", "standard", "requirement", ""):
                data["sap_metrics"].append({
                    "metric": cells[0],
                    "required": cells[1],
                    "current": cells[2],
                })

    # To-Do items
    todo_m = re.search(r"You have (\d+ To Do|\d+ To Dos|no To Dos)", text, re.I)
    if todo_m:
        data["to_do_count"] = todo_m.group(1)

    # Counselor
    coun_m = re.search(r"Financial Aid Counselor\s+([A-Z][a-z]+ [A-Z][a-z]+)", text)
    if coun_m:
        data["counselor"] = coun_m.group(1)

    # Links
    seen_links = set()
    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = a["href"]
        if any(k in t.lower() for k in ["awards", "to dos", "types of aid", "calendar", "cost calculator", "sap status"]):
            if (t, h) not in seen_links:
                seen_links.add((t, h))
                data["links"].append({"title": t, "url": h})

    return data
