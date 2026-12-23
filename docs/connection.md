# Connection and errors
<!-- agent-hint
covers: the request delay, session, proxy, timeout, search and errors
source: pytvtropes/transport.py, pytvtropes/search.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: index.md
-->

This page sets how pytvtropes reaches tvtropes.org and shows the errors. The example uses [synthetic pages](fixtures/README.md).

## Example

```python
import requests
import pytvtropes

pytvtropes.set_delay(5)
try:
    pytvtropes.get_trope("RefusedPage")
except requests.HTTPError as error:
    print(error.response.status_code)
```

```text
403
```

## Delay

The default time between requests is 1 second. `set_delay(seconds)` changes it for the whole process. pytvtropes does not retry.

## Session

All page requests use one session: an `unblock_requests.CloudflareSession`, which can pass bot checks of a site. Check that the site permits your use. The client sends a Firefox `User-Agent` and a `Referer` of the site.

| Task | Code |
| :--- | :--- |
| Set a proxy | `pytvtropes.transport.get_session().proxies.update({"https": "http://127.0.0.1:3128"})` |
| Set a time limit for one page | `pytvtropes.get_html("/pmwiki/pmwiki.php/Main/ExampleTrope", timeout=30)` |
| Use plain `requests` | `pytvtropes.use_requests(True)` |
| Start a new session | `pytvtropes.reset_session()` |

The time limit of a request is 30 seconds. To change it for all calls, set `pytvtropes.transport.get_session().timeout`.

## Search

`pytvtropes.search(query)` asks for `/pmwiki/search_result.php`. The results are made by JavaScript, so without a FlareSolverr server the call raises `TVTropesError`. With a server, an empty list means that the search has no hit. A page that the server did not render raises `TVTropesError`. `PYTVTROPES_FLARESOLVERR_URL` or the argument `flaresolverr_url` gives its address.

The query can name a namespace with `inurl:`, which the search engine of the site reads. `search("inurl:Main chekhov gun")` asks for trope pages, and `search("inurl:Film inception")` asks for pages of `Film`.

Each hit is a `SearchResult`. `title`, `url` and `snippet` come from the result page. `namespace` and `page` come from the address, and `tvtropes_id` joins them as `Namespace/Page`. All three are empty when the address is not a wiki page.

## Errors

| Error | Cause |
| :--- | :--- |
| `requests.HTTPError` | HTTP status 400 or higher |
| `TVTropesError` | A page that cannot be read, or a FlareSolverr server that gives no page. It is a subclass of `RuntimeError` |
| `pytvtropes.PageNotFound` | The site says, with status 200, that it has no such article. It is a subclass of `TVTropesError` |
| `RuntimeError` | The server sent a challenge page or a block page |
| `requests.ConnectionError`, `requests.Timeout` | Network failure or no answer in time, without `curl-cffi` |
| `ValueError` | A work name without a namespace, or an unknown dataset config |

A page whose HTML has no `main-article` element raises `TVTropesError`.

---
[← Datasets](dataset.md) · [Home](index.md)
