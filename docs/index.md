# pytvtropes documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

pytvtropes turns TV Tropes pages into Python objects that link tropes to works.

Read the [limits of the site](../README.md#limits-of-the-site) first. To install the library, see the [quickstart](../README.md#quickstart).

## Pages

| Page | What you get there |
| :--- | :--- |
| [Read pages](client.md) | Tropes, works, indexes, fields, command line |
| [Datasets](dataset.md) | The JSONL export and its fields |
| [Connection and errors](connection.md) | Delay, session, proxy, timeout, search, errors |
