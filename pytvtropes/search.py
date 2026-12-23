"""Search TVTropes via its site-search page (Google Custom Search Engine).

TVTropes embeds a Google CSE widget at ``/pmwiki/search_result.php?q=<query>``.
The search results are rendered client-side by Google's CSE JavaScript —
a plain HTTP request receives the shell page with an empty ``<div
class="gcse-search">``; results only appear after JS executes.

To get rendered results without a headed browser this module uses FlareSolverr
(configured via ``PYTVTROPES_FLARESOLVERR_URL`` or the ``flaresolverr_url``
argument).  When no FlareSolverr URL is configured, ``search()`` falls back to
plain HTML parsing of the shell page, which holds no result, so it raises
:class:`~pytvtropes.transport.TVTropesError`.

Examples::

    # Basic usage (FlareSolverr auto-detected from env):
    from pytvtropes.search import search
    results = search("chekhov gun")
    for r in results:
        print(r.title, r.url, r.namespace, r.page)

    # Explicit FlareSolverr URL:
    results = search("villain trope", flaresolverr_url="http://localhost:8191")

FlareSolverr setup example (docker)::

    docker run -d --name=flaresolverr -p 8191:8191 ghcr.io/flaresolverr/flaresolverr:latest

Export ``PYTVTROPES_FLARESOLVERR_URL=http://localhost:8191`` before running.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

from pytvtropes._parse import link_to_id
from pytvtropes._clean import clean
from pytvtropes.transport import TVTropesError

_SEARCH_PATH = "/pmwiki/search_result.php"
_BASE = "https://tvtropes.org"

# Google Custom Search Engine cx used by TVTropes.
_CSE_CX = "006443654034974345143:qip-ogb9ejc"


@dataclass
class SearchResult:
    """A single hit from a TVTropes site search.

    Attributes:
        title:     Page title as rendered in the search result.
        url:       Canonical ``https://tvtropes.org/pmwiki/pmwiki.php/…`` URL.
        snippet:   Short description snippet from the search result.
        namespace: PmWiki namespace extracted from the URL (e.g. ``"Main"``).
        page:      PmWiki page slug extracted from the URL.
    """

    title: str
    url: str
    snippet: str = ""
    namespace: str = ""
    page: str = ""

    @property
    def tvtropes_id(self) -> str:
        """``Namespace/Page`` canonical id, or empty string if not parseable."""
        if self.namespace and self.page:
            return f"{self.namespace}/{self.page}"
        return ""


def _parse_search_html(html: str) -> List[SearchResult]:
    """Parse rendered search-result HTML into :class:`SearchResult` objects.

    Works on both FlareSolverr-rendered output (Google CSE results injected)
    and plain HTML (returns empty list when CSE has not executed).
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    results: List[SearchResult] = []

    for item in soup.find_all("div", class_="gsc-result"):
        a = item.find("a", class_="gs-title")
        if a is None:
            continue
        # data-ctorig is the real destination URL; href goes through Google redirect
        href = a.get("data-ctorig") or a.get("href", "")
        if not href or "tvtropes.org" not in href:
            continue
        title = clean(a.get_text())
        snippet_el = item.find("div", class_="gs-snippet") or item.find(
            "td", class_="gsc-table-cell-snippet-close"
        )
        snippet = clean(snippet_el.get_text()) if snippet_el else ""
        parsed = link_to_id(href)
        namespace, page = parsed if parsed else ("", "")
        results.append(
            SearchResult(
                title=title,
                url=href,
                snippet=snippet,
                namespace=namespace,
                page=page,
            )
        )

    return results


def _fetch_via_flaresolverr(url: str, flaresolverr_url: str, timeout: int = 35) -> str:
    """Fetch *url* through FlareSolverr and return the rendered HTML."""
    import requests  # noqa: PLC0415

    payload = {
        "cmd": "request.get",
        "url": url,
        "maxTimeout": 30000,
    }
    resp = requests.post(
        f"{flaresolverr_url.rstrip('/')}/v1",
        json=payload,
        timeout=timeout,
    )
    resp.raise_for_status()
    data = resp.json()
    solution = data.get("solution", {})
    if data.get("status") != "ok" or solution.get("status", 200) >= 400 or not solution.get("response"):
        raise TVTropesError(f"FlareSolverr gave no page: {data.get('message') or solution.get('status')}")
    return solution["response"]


def _resolve_flaresolverr_url(explicit: Optional[str]) -> Optional[str]:
    if explicit:
        return explicit
    return os.environ.get("PYTVTROPES_FLARESOLVERR_URL") or None


def search(
    query: str,
    *,
    flaresolverr_url: Optional[str] = None,
    timeout: int = 35,
) -> List[SearchResult]:
    """Search tvtropes.org for *query* and return a list of :class:`SearchResult`.

    Args:
        query:            The search term (e.g. ``"chekhov gun"``).
        flaresolverr_url: FlareSolverr base URL (e.g. ``"http://localhost:8191"``).
                          Falls back to the ``PYTVTROPES_FLARESOLVERR_URL``
                          environment variable.  When neither is set the raw
                          page holds no results and the call raises.
        timeout:          HTTP timeout passed to FlareSolverr, in seconds.

    Returns:
        A list of :class:`SearchResult` objects, or ``[]`` when the query has
        no hits.

    Raises:
        TVTropesError: when the page holds no rendered result.
    """
    import urllib.parse

    search_url = f"{_BASE}{_SEARCH_PATH}?q={urllib.parse.quote_plus(query)}"
    fs_url = _resolve_flaresolverr_url(flaresolverr_url)

    if fs_url:
        html = _fetch_via_flaresolverr(search_url, fs_url, timeout=timeout)
    else:
        # Without a JS engine the GCSE results div is empty; return nothing
        # rather than hitting Google's API (which requires a key).
        from pytvtropes.transport import get_html  # noqa: PLC0415

        html = get_html(search_url)

    results = _parse_search_html(html)
    if not results and "gs-no-results-result" not in html:
        raise TVTropesError("the page holds no search result; FlareSolverr renders them")
    return results
