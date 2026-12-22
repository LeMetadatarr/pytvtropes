# pytvtropes
<!-- agent-hint
covers: what pytvtropes is, the limits of the site, how to install it and one first request
source: pytvtropes/trope.py, pytvtropes/transport.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pytvtropes is a Python scraper for [TV Tropes](https://tvtropes.org), a wiki about narrative devices (tropes) and the works that use them. It reads trope pages, work pages and index pages, and it writes tropes to JSONL files.

The site has no public API, so a change of its HTML can break the parser. pytvtropes downloads no images or other media files.

## Limits of the site

The [robots.txt of tvtropes.org](https://tvtropes.org/robots.txt) states:

- "As a condition of accessing this website, you agree to abide by the following content signals"
- "`Content-Signal: search=yes,ai-train=no`"
- "ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF RIGHTS UNDER ARTICLE 4 OF THE EUROPEAN UNION DIRECTIVE 2019/790"

The file refuses all paths to a list of AI crawlers and agents, which includes `ClaudeBot`, `Claude*`, `anthropic-ai`, `GPTBot` and `ChatGPT-User`. Do not connect such an agent to this scraper. For all other robots it disallows, among other paths, `/pmwiki/search_result.php` and `/pmwiki/relatedsearch.php`.

Do not use TV Tropes text to train or fine-tune a model. These docs could not read the terms or the content licence of the site, so they state neither. Read them on tvtropes.org in a browser before you copy, store or share text.

## Install

You need Python 3.11 or later. Install from a clone, because `pytvtropes` is not on PyPI.

```bash
git clone https://github.com/LeMetadatarr/pytvtropes
cd pytvtropes
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Quickstart

The output comes from [synthetic pages](docs/fixtures/README.md). The trope is invented.

```python
import pytvtropes

trope = pytvtropes.get_trope("ExampleTrope")
print(trope.name, trope.media_types)
for example in trope.examples:
    print(example.work_id, "-", example.work_title)
```

```text
Example Trope ['Film', 'Literature']
Film/ExampleMovie - Example Movie
Literature/ExampleNovel - Example Novel
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Read pages](docs/client.md) | Tropes, works, indexes, fields, command line |
| [Datasets](docs/dataset.md) | The JSONL export and its fields |
| [Connection and errors](docs/connection.md) | Delay, session, proxy, timeout, search, errors |

## License

The code is Apache-2.0. The licence does not cover the content of TV Tropes.
