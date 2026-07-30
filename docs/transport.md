# Transport

`pytvtropes.transport` handles HTTP. TVTropes serves its PmWiki over plain
HTTPS, so a request with a browser User-Agent succeeds directly. **No
FlareSolverr proxy is required.**

## Backend selection

`get_session()` builds a session lazily, preferring (in order):

1. `unblock_requests.CloudflareSession`, a pre-emptive anti-bot transport
   (CF bypass and Wayback fallback).
2. `curl-cffi` with browser impersonation (`firefox120` / `chrome124` / …).
3. plain `requests` (last resort).

```python
import pytvtropes
pytvtropes.set_delay(1.5)          # be polite
html = pytvtropes.get_html("/pmwiki/pmwiki.php/Main/ChekhovsGun")
```

## Throttling

A global minimum delay (default 1.0 s) is enforced between any two requests via
`set_delay(seconds)`. Every `get_html` call passes through the throttle.

## Forcing plain requests

For offline test recording (e.g. with `vcrpy`, which only intercepts
`requests`), force the plain backend:

```python
pytvtropes.use_requests(True)      # resets the session
```

Call `reset_session()` to drop the cached session at any time.

## Politeness

- Default 1 s delay. Raise it for bulk jobs.
- Browser User-Agent and `Referer` header are set.
- No headed browser or Selenium. HTTP only.

---
[← Dataset export](dataset.md) · [Home](index.md) · [Reverse-engineering notes →](reverse-engineering.md)
