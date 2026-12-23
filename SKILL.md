---
name: pytvtropes
description: Query TVTropes tropes and works for accessible voice-first access on behalf of users who cannot navigate the website.
---
# pytvtropes — TVTropes for agents

## When to use

Use this skill when a blind or voice-only user asks about a narrative device, wants to know what tropes appear in a film/book/show, or wants a plain-language explanation of a TVTropes concept. The site is visually dense and JavaScript-heavy; this library extracts structured text so agents can read results aloud without any screen interaction.

## Install

```bash
pip install pytvtropes   # a FlareSolverr solver enables search
```

## Core operations

### `get_trope(page, namespace="Main") -> Trope`

Fetch a single trope page. `page` is a WikiWord slug or a `"Namespace/Page"` id or a full URL.

```python
from pytvtropes import get_trope, get_laconic

trope = get_trope("ChekhovsGun")
print(trope.name)         # "Chekhov's Gun"
print(trope.description)  # multi-paragraph definition
print(trope.related)      # list of related trope ids, e.g. ["Main/ChekhovsBoomerang"]
print(trope.media_types)  # ["Film", "Literature", "Western Animation", ...]
for ex in trope.examples[:3]:
    print(ex.work_title, ex.media, ex.text)
```

Returned fields on `Trope`: `id`, `name`, `namespace`, `page`, `url`, `description`, `related` (list of trope ids), `examples` (list of `Example`), `media_types`.
`Example` fields: `trope_id`, `work_id`, `work_title`, `media`, `text`.

### `get_laconic(page, namespace="Main") -> str`

Fetch the one-sentence Laconic summary for a trope. Always try this first for voice output — it is one readable sentence.

```python
from pytvtropes import get_laconic

summary = get_laconic("ChekhovsGun")
# "Every element introduced in a story must be used later."
```

### `get_work(page, namespace="") -> Work`

Fetch a work page. Requires a `"Namespace/Page"` id because bare titles are ambiguous.

```python
from pytvtropes import get_work

work = get_work("Film/Inception")
print(work.title)       # "Inception"
print(work.media)       # "Film"
print(work.description) # lead paragraphs
print(work.tropes[:5])  # list of trope ids, e.g. ["Main/DreamWithinADream", ...]
```

Returned fields on `Work`: `id`, `title`, `namespace`, `page`, `url`, `media`, `description`, `tropes` (list of trope ids).

### `search(query, *, flaresolverr_url=None, timeout=35) -> List[SearchResult]`

Search tvtropes.org. Requires FlareSolverr because the site uses a JavaScript-rendered Google Custom Search widget.

```python
from pytvtropes import search

results = search("villain trope", flaresolverr_url="http://localhost:8191")
for r in results:
    print(r.title, r.namespace, r.page, r.snippet)
```

Raises `TVTropesError` when the page holds no rendered result, as without FlareSolverr. Returns `[]` only when the page says that there is no result. `SearchResult` fields: `title`, `url`, `snippet`, `namespace`, `page`, `tvtropes_id`.

### `list_index(page="Tropes", namespace="Main") -> List[Tuple[str, str]]`

Return `(namespace, page)` pairs linked from an index page — a structured way to discover trope slugs.

```python
from pytvtropes import list_index

pairs = list_index("NarrativeTropes")
# [("Main", "ChekhovsGun"), ("Main", "PlotArmor"), ...]
```

### `iter_tropes(seeds=None) -> Iterator[Tuple[str, str]]`

Yield distinct `(namespace, page)` trope ids across multiple seed index pages. Default seeds: `Tropes`, `NarrativeTropes`, `GenreTropes`, `MediaTropes`, `TopicalTropes`.

```python
from pytvtropes import iter_tropes

for ns, page in iter_tropes():
    print(ns, page)  # "Main", "ChekhovsGun" ...
```

## Access notes

Page fetches (`get_trope`, `get_work`, `list_index`, `iter_tropes`) work with a plain HTTP request — no solver needed.

`search` hits TVTropes's Google Custom Search Engine widget, which only renders results after JavaScript runs. Set the environment variable `PYTVTROPES_FLARESOLVERR_URL=http://localhost:8191` or pass `flaresolverr_url="http://localhost:8191"` explicitly. Run FlareSolverr locally with Docker:

```bash
docker run -d --name=flaresolverr -p 8191:8191 ghcr.io/flaresolverr/flaresolverr:latest
```

## Speaking the results (accessibility)

- Always read the **laconic summary first** (`get_laconic`): one sentence, no jargon, before the full description.
- For trope examples, **group by medium** on request: "In Film: … In Literature: … In Animation: …" using `ex.media` to bucket `trope.examples`.
- For "what tropes are in `<work>`": call `get_work("Namespace/Title")`, then read `work.tropes` as a plain list — "This work uses: Chekhov's Gun, Plot Armor, The Hero's Journey…".
- Keep answers short by default; offer "want more examples?" before listing all entries — trope pages can have hundreds of examples.
