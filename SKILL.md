---
name: pytvtropes
description: Read TV Tropes pages with the pytvtropes library.
---
# pytvtropes

## Install

`pytvtropes` is not on PyPI. Install from a clone, with Python 3.11 or later.

```bash
git clone https://github.com/LeMetadatarr/pytvtropes
cd pytvtropes
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Calls

| Call | Returns |
| :--- | :--- |
| `get_laconic(page)` | A one-sentence summary. Pass the page name, not `Main/Page`. An empty string can mean an error |
| `get_trope(page)` | A trope with its examples |
| `get_work("Namespace/Page")` | A work with its tropes |
| `list_index(page)` | The links of an index page |
| `search(query)` | `SearchResult` hits. It needs a FlareSolverr server |

The pages [Read pages](docs/client.md) and [Connection and errors](docs/connection.md) give the fields and the limits.

## How to report results

- Name TV Tropes as the source and give the page address.
- A list of examples can be incomplete, and an empty list can come from a changed page.
