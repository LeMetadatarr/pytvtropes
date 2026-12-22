---
name: pytvtropes
description: Read TV Tropes pages with the pytvtropes library. The robots.txt of the site refuses many AI agents, so check it before you send a request.
---
# pytvtropes

## Before you use it

The [robots.txt of tvtropes.org](https://tvtropes.org/robots.txt) refuses a list of AI crawlers and agents, and it sets `ai-train=no`. An agent that the file refuses must send no request to the site, and must take no other route to its pages. Give the user the address of the page as an alternative. Read the [limits in the README](README.md#limits-of-the-site).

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
| `get_laconic(page)` | A one-sentence summary. An empty string can mean an error |
| `get_trope(page)` | A trope with its examples |
| `get_work("Namespace/Page")` | A work with its tropes |
| `list_index(page)` | The links of an index page |

The pages [Read pages](docs/client.md) and [Connection and errors](docs/connection.md) give the fields and the limits. Do not use `search`: the `robots.txt` disallows its path.

## How to report results

- Name TV Tropes as the source and give the page address.
- A list of examples can be incomplete.
