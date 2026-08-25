"""
Parser for myUMBC Personal & Directory Info (/profile/about)
Extracts Campus ID, username, library ID, email aliases, and directory verification status.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_about(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("div", id="content") or soup.find("body")

    data: Dict[str, Any] = {
        "name": "",
        "campus_id": "",
        "username": "",
        "library_id": "",
        "primary_email": "",
        "email_aliases": [],
        "verification_status": "",
        "raw_fields": {},
    }

    # Extract name from title or header
    title_el = soup.find("title")
    if title_el:
        m = re.search(r"^(.*?)\s*/\s*(?:About|Profile)", title_el.get_text(strip=True))
        if m:
            data["name"] = m.group(1).strip()

    text = " ".join(main.get_text(" ", strip=True).split()) if main else ""

    # Verification status
    ver_m = re.search(r"Last verified\s+([^V]+?)(?:Verify|$)", text, re.I)
    if ver_m:
        data["verification_status"] = f"Last verified {ver_m.group(1).strip()}"

    # Campus ID
    id_m = re.search(r"Campus Id\s*([A-Z]{2}\d{5})", text, re.I)
    if id_m:
        data["campus_id"] = id_m.group(1)
    else:
        id_fallback = re.search(r"\b([A-Z]{2}\d{5})\b", text)
        if id_fallback:
            data["campus_id"] = id_fallback.group(1)

    # Username
    user_m = re.search(r"Username\s*([a-z0-9]+)", text, re.I)
    if user_m:
        data["username"] = user_m.group(1)

    # Library ID
    lib_m = re.search(r"Library ID\s*(\d{10,16})", text, re.I)
    if lib_m:
        data["library_id"] = lib_m.group(1)

    # Emails
    emails = re.findall(r"[\w\.\-]+@umbc\.edu", text)
    if emails:
        seen = []
        for e in emails:
            if e not in seen:
                seen.append(e)
        if seen:
            data["primary_email"] = seen[0]
            data["email_aliases"] = seen

    return data
