"""
Parser for myUMBC Notifications & Announcements (/profile/notifications)
Extracts urgent alert banners, parking/billing holds, and recent campus group feed items.
"""

import re
from typing import Any, Dict, List
from bs4 import BeautifulSoup


def parse_notifications(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")

    data: Dict[str, Any] = {
        "alerts": [],
        "posts": [],
    }

    # 1. Urgent Alert Items (only top-level alert cards)
    alert_cards = soup.find_all(class_=lambda c: c and "start-notifications__alert" in c and "start-notifications__item" in c)
    seen_alerts = set()

    for alert in alert_cards:
        # Avoid duplicate inner elements
        txt = " ".join(alert.get_text(" ", strip=True).split())
        title_el = alert.find(class_=lambda c: c and "title" in c) or alert.find(["h2", "h3", "h4", "strong"])
        title = title_el.get_text(strip=True) if title_el else ""

        if not title:
            # Match well-known titles
            for known in ["Parking Fines", "Past Due Account", "2026-2027 FAFSA", "FAFSA", "Emergency Alert"]:
                if known.lower() in txt.lower():
                    title = known
                    break

        if not title:
            title = txt[:30]

        if title not in seen_alerts:
            seen_alerts.add(title)
            data["alerts"].append({
                "title": title,
                "details": txt,
            })

    # 2. Feed Posts
    post_items = soup.find_all(class_=lambda c: c and "start-notifications__post" in c and "start-notifications__post-" not in c)
    seen_posts = set()

    for post in post_items:
        content_el = post.find(class_=lambda c: c and "start-notifications__post-content" in c) or post
        user_el = post.find(class_=lambda c: c and "start-notifications__post-user" in c)
        target_el = post.find(class_=lambda c: c and "start-notifications__post-target" in c)
        summary_el = post.find(class_=lambda c: c and "start-notifications__post-summary" in c)
        time_el = post.find(class_=lambda c: c and "start-notifications__event-time" in c)

        author = user_el.get_text(strip=True) if user_el else ""
        target = target_el.get_text(strip=True) if target_el else ""
        summary = summary_el.get_text(strip=True) if summary_el else ""
        event_time = time_el.get_text(strip=True) if time_el else ""

        full_text = " ".join(content_el.get_text(" ", strip=True).split())

        # Determine clean title
        title = ""
        if summary and not full_text.startswith(summary):
            # The text before summary is often the title
            s_idx = full_text.find(summary[:20])
            if s_idx > 0:
                title = full_text[:s_idx].strip()
        if not title:
            title = full_text[:60].strip()

        # Clean event time out of title
        if event_time and title.startswith(event_time):
            title = title[len(event_time):].strip()

        post_key = (title, author, summary[:30])
        if post_key not in seen_posts:
            seen_posts.add(post_key)
            data["posts"].append({
                "title": title or summary[:50],
                "author": author,
                "group": target,
                "time": event_time,
                "summary": summary or full_text[:140],
            })

    return data
