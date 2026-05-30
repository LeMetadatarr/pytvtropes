# AGENTS.md — pytvtropes

Python HTML scraper for the tvtropes.org PmWiki narrative-knowledge graph.
Fetches pages and parses HTML with best-effort selectors (may break on site
redesigns). Structured metadata only; never media files. Modelled on the
`pyiafd` HTML-scraper sibling.

## Layout

| Path | Role |
| --- | --- |
| `pytvtropes/__init__.py` | public API surface (`__all__`) |
| `pytvtropes/transport.py` | HTTP via `unblock_requests.CloudflareSession` (→ curl-cffi → requests); `get_html`, `set_delay`, `use_requests` |
| `pytvtropes/_clean.py` | text cleaning, `slug_to_title` |
| `pytvtropes/_parse.py` | BeautifulSoup parsing of PmWiki pages |
| `pytvtropes/_media.py` | namespace → media-type table |
| `pytvtropes/models.py` | `Trope`, `Work`, `Example` dataclasses |
| `pytvtropes/trope.py` | `get_trope` / `parse_trope` |
| `pytvtropes/work.py` | `get_work` / `parse_work` |
| `pytvtropes/index.py` | `list_index` / `iter_tropes` enumeration |
| `pytvtropes/ids.py` | flat `tvtropes_*` key-value dict converters, anchored on `tvtropes_id` |
| `pytvtropes/dataset.py` | `export_jsonl` / `export_all` → `tropes`, `trope_examples` configs |

## The graph

- **Trope** page = `Main/<Trope>`; carries name, namespace, description, related
  tropes, and `Example` edges grouped by media-type folder.
- **Work** page = `<Namespace>/<Work>`; namespace encodes the medium.
- **Example** = edge `(trope_id, work_id, media, text)`. One per cited work.
- Canonical id: `tvtropes_id` = `<Namespace>/<Page>` (WikiWord slug).

## Parsing notes

- Content lives in `<div id="main-article"> … </article>`.
- Description = lead `<p>` paragraphs before the first folder / example list.
- Examples = top-level `<li>` under each `<div class="folder">`; the first
  `<a class="twikilink">` is the work. A leading `Main/` link in an example is a
  trope reference, not a work — skipped as an edge.
- Disambiguation/franchise pages (e.g. `Film/BackToTheFuture`) list sub-pages,
  not tropes; the trope-centric path is the reliable extraction route.

## Conventions

- Branches: `dev` (work) → `master` (release); default `dev`. Never `main`.
- Private repo under the **TigreGotico** org.
- Commit identity `JarbasAi <jarbasai@mailfence.com>`.
- Never edit `version.py` beyond the initial seed; versions bump from
  conventional-commit prefixes once CI is wired.

## Tests

- Offline, fixture-based: `pytest -q` (uses `tests/fixtures/ChekhovsGun.html`).
- Live smoke: `pytest -m live` (hits tvtropes.org).

## TODO

See `TODO.md`. Notably: no `.github/workflows` yet — wire up `gh-automations`
reusable workflows.
