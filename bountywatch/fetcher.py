"""HTTP fetching for BountyWatch — stdlib only.

Fetches public pages listed in the user's own watchlist. Uses an honest
User-Agent so site owners can see what is polling them and why.
"""

from __future__ import annotations

import ssl
import urllib.request
from dataclasses import dataclass

USER_AGENT = "BountyWatch/0.1 (+https://github.com/xthethemit/bountywatch)"
TIMEOUT_SECONDS = 30


@dataclass
class FetchResult:
    url: str
    status: int
    html: str
    fetched_at: str  # ISO-8601 UTC


def fetch(url: str, fetched_at: str) -> FetchResult:
    """Fetch one URL and return its raw HTML. Raises on network errors."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS, context=context) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        body = response.read().decode(charset, errors="replace")
        return FetchResult(url=url, status=response.status, html=body, fetched_at=fetched_at)
