# pytvtropes

Python HTML scraper for tvtropes.org.

## Map

| Path | Holds |
| :--- | :--- |
| `pytvtropes/trope.py`, `work.py`, `index.py` | Page calls |
| `pytvtropes/_parse.py` | BeautifulSoup parser |
| `pytvtropes/models.py` | `Trope`, `Work`, `Example` |
| `pytvtropes/transport.py` | Shared session and request delay |
| `pytvtropes/search.py` | Site search through FlareSolverr |
| `pytvtropes/dataset.py`, `ids.py` | JSONL export and flat dictionaries |
| `tests/` | Offline parser tests on saved pages, and tests marked `live` |
| `docs/fixtures/` | Synthetic pages for the examples of the docs |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest -q
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

CI checks the examples with `.github/workflows/docs.yml`, which calls the checker of [LeMetadatarr/.github](https://github.com/LeMetadatarr/.github).

## Rules

- The `robots.txt` of tvtropes.org refuses AI agents. Do not send requests to the site from an agent, and do not take another route to its pages.
- Tests and docs checks send no request to the site.
- Docs examples use invented pages.
- A change of a model field changes the tables in `docs/`.
- Never edit `pytvtropes/version.py` or `CHANGELOG.md`. The release workflows write them.
