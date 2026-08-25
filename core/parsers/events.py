"""
Parser for myUMBC Campus Events (/events)
Extracts upcoming campus events, workshops, fairs, meeting times, and locations.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_events(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    events: List[Dict[str, Any]] = []
    seen_titles = set()

    # 1. Primary Featured Event
    feat_primary = soup.find(class_=lambda c: c and "events-home__featured-primary-info" in c)
    if feat_primary:
        t_el = feat_primary.find(class_=lambda c: c and "events-home__featured-primary-title" in c)
        if t_el:
            t_str = t_el.get_text(strip=True)
            full_txt = " ".join(feat_primary.get_text(" ", strip=True).split())
            time_m = re.search(r"^(Tomorrow|Today|[A-Za-z]{3,9}\s+\d{1,2})\s+(\d{1,2}(?::\d{2})?\s*(?:AM|PM))", full_txt)
            time_str = f"{time_m.group(1)} {time_m.group(2)}" if time_m else ""
            seen_titles.add(t_str.lower())
            events.append({
                "title": t_str,
                "time": time_str,
                "location": "",
                "stats": "",
                "url": "https://my.umbc.edu/events",
            })

    # 2. Secondary Featured Events
    feat_secondaries = soup.find_all(class_=lambda c: c and "events-home__featured-secondary" in c and "events-home__featured-secondary-" not in c)
    for sec in feat_secondaries:
        t_el = sec.find(class_=lambda c: c and "events-home__featured-secondary-title" in c)
        if t_el:
            t_str = t_el.get_text(strip=True)
            full_txt = " ".join(sec.get_text(" ", strip=True).split())
            time_m = re.search(r"^([A-Za-z]{3,9}\s*·?\s*\d{1,2}?\s*(?:AM|PM)?|[A-Za-z]{3}\s+\d{1,2}\s*·\s*\d{1,2}\s*(?:AM|PM)|Thu\s*·\s*\d{1,2}\s*(?:AM|PM))", full_txt)
            time_str = time_m.group(1).strip() if time_m else ""
            stats_m = re.search(r"(\d+\s*paws.*)$", full_txt)
            stats_str = stats_m.group(1).strip() if stats_m else ""

            if t_str.lower() not in seen_titles:
                seen_titles.add(t_str.lower())
                events.append({
                    "title": t_str,
                    "time": time_str,
                    "location": "",
                    "stats": stats_str,
                    "url": "https://my.umbc.edu/events",
                })

    # 3. Section Events (Trending, Weekend, New, etc.)
    sec_events = soup.find_all(class_=lambda c: c and "events-home__section-event" in c and "events-home__section-event-" not in c)
    for sec in sec_events:
        t_el = sec.find(class_=lambda c: c and "events-home__section-event-title" in c)
        if t_el:
            t_str = t_el.get_text(strip=True)
            full_txt = " ".join(sec.get_text(" ", strip=True).split())

            # Time extraction
            time_m = re.search(r"^(Today\s+\d{1,2}(?::\d{2})?\s*(?:AM|PM)|Tomorrow\s+\d{1,2}(?::\d{2})?\s*(?:AM|PM)|[A-Za-z]{3}\s+\d{1,2}\s*·\s*\d{1,2}(?::\d{2})?\s*(?:AM|PM)|[A-Za-z]{3}\s*·\s*\d{1,2}(?::\d{2})?\s*(?:AM|PM))", full_txt)
            time_str = time_m.group(1).strip() if time_m else ""

            # Location / Stats extraction
            stats_m = re.search(r"(\d+\s*paws.*)$", full_txt)
            stats_str = stats_m.group(1).strip() if stats_m else ""

            loc = ""
            if "Online" in full_txt:
                loc = "Online"
            elif "Off Campus" in full_txt:
                loc = "Off Campus"
            elif "Library" in full_txt:
                loc = "AOK Library"
            elif "University Center" in full_txt or "UC" in full_txt:
                loc = "University Center"
            elif "The Commons" in full_txt:
                loc = "The Commons"
            elif "RAC" in full_txt or "Retriever Activities Center" in full_txt:
                loc = "RAC"

            a_tag = sec.find("a", href=True)
            url = f"https://my.umbc.edu{a_tag['href']}" if (a_tag and a_tag['href'].startswith('/')) else (a_tag['href'] if a_tag else "https://my.umbc.edu/events")

            if t_str.lower() not in seen_titles:
                seen_titles.add(t_str.lower())
                events.append({
                    "title": t_str,
                    "time": time_str,
                    "location": loc,
                    "stats": stats_str,
                    "url": url,
                })

    return events
