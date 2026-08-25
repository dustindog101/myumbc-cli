"""
Parser for myUMBC People Directory Search (/search/people?query=...)
Extracts names, pronouns, titles, departments, email addresses, phone numbers, and offices.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_people_search(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    results: List[Dict[str, Any]] = []

    people_cards = soup.find_all(class_=lambda c: c and "people-result" in c and "people-result__" not in c)
    for card in people_cards:
        name_el = card.find(class_=lambda c: c and "people-result__name" in c)
        pronouns_el = card.find(class_=lambda c: c and "people-result__pronouns" in c)
        identity_el = card.find(class_=lambda c: c and "people-result__identity-text" in c)
        contact_el = card.find(class_=lambda c: c and "people-result__contact" in c)

        name = name_el.get_text(strip=True) if name_el else ""
        pronouns = pronouns_el.get_text(strip=True) if pronouns_el else ""
        if pronouns and name.endswith(pronouns):
            name = name[:-len(pronouns)].strip()

        identity_text = " ".join(identity_el.get_text(" ", strip=True).split()) if identity_el else ""
        # Remove name from start of identity_text
        if name and identity_text.startswith(name):
            identity_text = identity_text[len(name):].strip()

        contact_text = " ".join(contact_el.get_text(" ", strip=True).split()) if contact_el else ""

        # Extract email, phone, office
        email_m = re.search(r"[\w\.\-]+@umbc\.edu", contact_text)
        email = email_m.group(0) if email_m else ""

        phone_m = re.search(r"\b\d{3}[-\.]\d{3}[-\.]\d{4}\b", contact_text)
        phone = phone_m.group(0) if phone_m else ""

        office = contact_text
        if email:
            office = office.replace(email, "").strip()
        if phone:
            office = office.replace(phone, "").strip()

        if name or email:
            results.append({
                "name": name,
                "pronouns": pronouns,
                "title_dept": identity_text,
                "email": email,
                "phone": phone,
                "office": office,
            })

    return results
