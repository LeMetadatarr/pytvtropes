"""HTTP transport for tvtropes.org (PmWiki).

TVTropes serves its PmWiki pages over plain HTTPS.  A direct request with a
browser User-Agent works; no FlareSolverr proxy is required.  Per workspace
convention the transport prefers :class:`unblock_requests.CloudflareSession`
(pre-emptive anti-bot + Wayback fallback), falling back to ``curl-cffi``
browser impersonation and finally plain ``requests``.
"""
from __future__ import annotations

import time
from typing import Any, Optional

BASE_URL = "https://tvtropes.org"
TIMEOUT = 30


class TVTropesError(RuntimeError):
    """The site gave a page that cannot be read."""


class PageNotFound(TVTropesError):
    """The site says that it has no such article."""


_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": BASE_URL + "/",
}

_session: Optional[Any] = None
_last_request: float = 0.0
_min_delay: float = 1.0  # seconds between requests; be polite to the wiki
_force_requests: bool = False


def set_delay(seconds: float) -> None:
    """Set the minimum delay between HTTP requests (default: 1.0 s)."""
    global _min_delay
    _min_delay = max(0.0, seconds)


def use_requests(enabled: bool = True) -> None:
    """Force the plain ``requests`` backend instead of the anti-bot session.

    Useful for offline test recording, since ``vcrpy`` can only intercept
    ``requests``.  Resets any existing session.
    """
    global _force_requests
    _force_requests = enabled
    reset_session()


def _make_session() -> Any:
    if _force_requests:
        import requests

        session = requests.Session()
        session.headers.update(_HEADERS)
        return session
    try:
        from unblock_requests import CloudflareSession

        session = CloudflareSession()
        session.headers.update(_HEADERS)
        return session
    except ImportError:
        pass
    try:
        import curl_cffi.requests as cffi_requests  # type: ignore
        from curl_cffi import BrowserType

        supported = {e.value for e in BrowserType}
        for candidate in ("firefox120", "firefox135", "chrome124", "chrome136"):
            if candidate in supported:
                impersonate = candidate
                break
        else:
            impersonate = next(iter(supported))
        session = cffi_requests.Session(impersonate=impersonate)
        session.headers.update(_HEADERS)
        return session
    except ImportError:
        import requests

        session = requests.Session()
        session.headers.update(_HEADERS)
        return session


def get_session() -> Any:
    global _session
    if _session is None:
        _session = _make_session()
    return _session


def reset_session() -> None:
    """Force a new HTTP session on the next request."""
    global _session
    _session = None


def _throttle() -> None:
    global _last_request
    elapsed = time.time() - _last_request
    if elapsed < _min_delay:
        time.sleep(_min_delay - elapsed)
    _last_request = time.time()


def get_html(path: str, **kwargs: Any) -> str:
    """GET a TVTropes page (path or absolute URL) and return the HTML body.

    Raises:
        requests.HTTPError / curl_cffi error: on non-2xx HTTP responses.
    """
    _throttle()
    url = path if path.startswith("http") else f"{BASE_URL}{path}"
    session = get_session()
    # a CloudflareSession holds a default timeout that a caller can set
    kwargs.setdefault("timeout", getattr(session, "timeout", None) or TIMEOUT)
    resp = session.get(url, **kwargs)
    resp.raise_for_status()
    return resp.text
