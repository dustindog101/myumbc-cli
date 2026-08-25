"""
Parser for myUMBC Billing & Student Business Services (/profile/billing)
Extracts Due Now balance, Total Balance, Residency classification, and SBS payment links.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_billing(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")
    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    data: Dict[str, Any] = {
        "due_now": "",
        "total_balance": "",
        "residency_status": "",
        "links": [],
    }

    # Balances
    due_m = re.search(r"Due Now\s+(\$[\d,\.]+)", text)
    if due_m:
        data["due_now"] = due_m.group(1)

    tot_m = re.search(r"Total Balance\s+(\$[\d,\.]+)", text)
    if tot_m:
        data["total_balance"] = tot_m.group(1)

    res_m = re.search(r"Residency Status\s*:\s*([A-Za-z\-]+)", text, re.I)
    if res_m:
        data["residency_status"] = res_m.group(1)
    else:
        res_m2 = re.search(r"Residency Status\s*(?:\([^)]*\))?\s*([A-Za-z\-]+)", text, re.I)
        if res_m2:
            data["residency_status"] = res_m2.group(1)

    # Links
    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = a["href"]
        if any(k in t.lower() for k in ["account inquiry", "payments", "tuition", "payment plan", "sbs", "pay now"]):
            data["links"].append({"title": t, "url": h})

    return data
