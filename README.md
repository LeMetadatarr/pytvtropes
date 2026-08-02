# pytvtropes

Python HTML scraper for the [tvtropes.org](https://tvtropes.org) PmWiki, a
catalogue of narrative devices (*tropes*) and the media *works* that use them.
TVTropes has no public API. `pytvtropes` fetches pages and parses the HTML with
best-effort CSS/tag selectors that **may break on site redesigns**.

`pytvtropes` extracts **structured metadata only**: trope definitions and the
trope&harr;work cross-reference graph. It never downloads media files.

## Install

```bash
pip install -e . --no-deps   # then provide unblock_requests + beautifulsoup4
```

Transport prefers `unblock_requests.CloudflareSession`, falling back to
`curl-cffi` and then plain `requests`. TVTropes serves PmWiki over plain HTTPS.
A browser User-Agent is enough, so no FlareSolverr proxy is needed.

## The graph

Three entities map onto the wiki structure:

| Entity    | Page                                   | `tvtropes_id`        |
| --------- | -------------------------------------- | -------------------- |
| `Trope`   | `Main/<Trope>`                         | `Main/ChekhovsGun`   |
| `Work`    | `<Namespace>/<Work>`                   | `Film/Inception`     |
| `Example` | an edge `(trope, work, media)`         | none (an edge, no page) |

## Quick start

```python
import pytvtropes

trope = pytvtropes.get_trope("ChekhovsGun")
print(trope.name)            # "Chekhov's Gun"
print(trope.description)     # lead definition paragraphs
print(trope.related[:3])     # ['Main/Foreshadowing', ...]

for ex in trope.examples[:3]:
    print(ex.media, ex.work_id, "-", ex.work_title)
    # "Film" "Film/Inception" - "Inception"

work = pytvtropes.get_work("Film/Inception")
print(work.media, work.title, len(work.tropes))
```

Enumerate trope slugs via index pages:

```python
for namespace, page in pytvtropes.iter_tropes():
    print(namespace, page)        # ('Main', 'ChekhovsGun'), ...
```

## External ID converters

`pytvtropes.ids` serialises models into flat `tvtropes_*` key-value dicts,
anchored on a canonical `tvtropes_id`:

```python
from pytvtropes.ids import trope_to_extra, work_to_extra
extra = trope_to_extra(trope)
extra["tvtropes_id"]   # "Main/ChekhovsGun"
```

## Dataset export

```python
tropes = [pytvtropes.get_trope(p) for p in ("ChekhovsGun", "BrickJoke")]
pytvtropes.export_all(tropes, "./tvtropes_data")
# writes tropes.jsonl + trope_examples.jsonl + manifest.json
```

See [`docs/`](docs/) for the full reference and [`docs/dataset.md`](docs/dataset.md)
for the HF-publishable configs. Source attribution and the non-commercial note
are in [`PROVENANCE.md`](PROVENANCE.md).

## Related projects

- [LeMetadatarr/unblock_requests](https://github.com/LeMetadatarr/unblock_requests):
  the `requests.Session` subclass that gives `pytvtropes` its Cloudflare bypass.

## CLI

```bash
python -m pytvtropes trope ChekhovsGun
python -m pytvtropes work Film/Inception
python -m pytvtropes index Tropes
python -m pytvtropes export ChekhovsGun BrickJoke --out ./tvtropes_data
```

## License

Apache-2.0. Scraped content is owned by TVTropes and its contributors
(CC BY-NC-SA); see `PROVENANCE.md`.
