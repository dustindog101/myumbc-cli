"""
High-Performance HTTP Client for myUMBC
Direct HTTP/1.1 requests with cached session cookies and automatic headers.
"""

import json
import urllib.parse
import urllib.request
from typing import Optional

from core.config import MYUMBC_BASE
from core.session import get_cookie_header, require_session


class MyUMBCClient:
    def __init__(self, base_url: str = MYUMBC_BASE, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )

    def _get_headers(self) -> dict:
        cookie_hdr = get_cookie_header()
        return {
            "Cookie": cookie_hdr,
            "User-Agent": self._user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def fetch_html(self, path: str, params: dict | None = None) -> str:
        """Fetch raw HTML content from an endpoint."""
        clean_path = path if path.startswith("/") else f"/{path}"
        url = f"{self.base_url}{clean_path}"
        if params:
            query = urllib.parse.urlencode(params)
            url = f"{url}?{query}"

        req = urllib.request.Request(url, headers=self._get_headers())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", errors="ignore")
                raise RuntimeError(f"HTTP {resp.status} fetching {url}")
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 302):
                raise RuntimeError(f"Session expired or unauthorized (HTTP {e.code})")
            raise RuntimeError(f"HTTP Error {e.code} for {url}")
        except Exception as e:
            raise RuntimeError(f"Network error requesting {url}: {e}")

    def get_profile(self) -> str:
        return self.fetch_html("/profile")

    def get_about(self) -> str:
        return self.fetch_html("/profile/about")

    def get_degree(self) -> str:
        return self.fetch_html("/profile/degree")

    def get_grades(self) -> str:
        return self.fetch_html("/profile/grades")

    def get_billing(self) -> str:
        return self.fetch_html("/profile/billing")

    def get_financial_aid(self) -> str:
        return self.fetch_html("/profile/financialaid")

    def get_registration(self) -> str:
        return self.fetch_html("/profile/registration")

    def get_notifications(self) -> str:
        return self.fetch_html("/profile/notifications")

    def search_people(self, query: str) -> str:
        return self.fetch_html("/search/people", params={"query": query})

    def get_events(self) -> str:
        return self.fetch_html("/events")
