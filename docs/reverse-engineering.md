# Reverse-engineering Notes: TVTropes Search and Data Endpoints

## Summary

TVTropes has **no native JSON/AJAX API**. A Google Custom Search Engine (CSE)
widget serves all search results and renders them client-side. The rest
of the site is a plain PmWiki installation that returns full HTML pages.

---

## Search

### Endpoint

```
GET https://tvtropes.org/pmwiki/search_result.php?q=<url-encoded query>
```

### How it works

The page embeds a Google CSE element:

```html
<div class="gcse-search"
     data-autocompletemaxcompletions="7"
     data-autosearchonload="true"
     data-enableautocomplete="true"
     data-enablehistory="true"
     id="searchResults">
</div>
```

Google CSE script:
```
https://cse.google.com/cse.js?cx=006443654034974345143:qip-ogb9ejc
```

The CSE `cx` is `006443654034974345143:qip-ogb9ejc`.  The results are fetched
from Google's servers and injected into the DOM entirely by client-side
JavaScript.  A plain `requests.get()` of the search URL receives the page
shell with an **empty** result container.

### Obtaining rendered results

Use [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr) to execute
JavaScript and return the rendered HTML.  Export
`PYTVTROPES_FLARESOLVERR_URL=http://localhost:8191` (adjust host/port to your
setup) and call `pytvtropes.search(query)`.

```bash
# docker run (example)
docker run -d --name=flaresolverr -p 8191:8191 \
  ghcr.io/flaresolverr/flaresolverr:latest
```

### Parsed result structure

Each rendered `<div class="gsc-result">` contains:

| Field | HTML location |
|---|---|
| Title | `<a class="gs-title">` text |
| URL | `<a class="gs-title" data-ctorig="…">` attribute |
| Snippet | `<div class="gs-snippet">` text |

The `data-ctorig` attribute holds the direct destination URL. `href` goes
through a Google redirect wrapper.

### Namespace filtering

TVTropes supports namespace-scoped searches via a `inurl:` prefix understood
by Google CSE:

```
q=inurl:Main+chekhov+gun   → trope pages only
q=inurl:Film+inception     → Film namespace only
```

---

## Related-search / Wick-check endpoint

```
GET https://tvtropes.org/pmwiki/relatedsearch.php?term=<Namespace/Page>
```

Returns an HTML page (not JSON) with a **Wick Check** panel showing:

- Redirect aliases pointing to this page
- A count of how many articles reference this page
- An alphabetical list of **all** Main-namespace trope links on the site. It is
  not filtered by relevance: it is a site-wide alphabetical index, not a
  semantic "related" list.

Useful for finding aliases/redirects (`<a href="/pmwiki/relatedsearch.php?term=…">`).

---

## Page types and namespaces

All page content is at `/pmwiki/pmwiki.php/<Namespace>/<Page>`.

Trope namespaces:

| Namespace | Content |
|---|---|
| `Main` | Trope definitions |
| `Laconic` | One-sentence trope summaries |
| `PlayingWith` | Trope variant examples (straight / inverted / exaggerated...) |
| `JustForFun` | Parody / humour pages |

Work namespaces:

| Namespace | Content |
|---|---|
| `Film`, `Literature`, `Series`, `Anime`, etc. | Work pages by media type |
| `Characters` | Character sheets for specific works |
| `Recap` | Episode recap pages |
| `YMMV` | Your Mileage May Vary (audience-reaction pages) |
| `Trivia` | Behind-the-scenes trivia for works |

---

## Transport notes

TVTropes is behind Cloudflare. Direct `requests` calls work for regular page
GETs (Cloudflare challenge is not triggered for crawlers using a Firefox UA).
The search page requires JS execution. Use FlareSolverr for that path.

```python
# Configure FlareSolverr URL (do not hard-code in committed code):
export PYTVTROPES_FLARESOLVERR_URL=http://localhost:8191
```

---
[← Transport](transport.md) · [Home](index.md)
