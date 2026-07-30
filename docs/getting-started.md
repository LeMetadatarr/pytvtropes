# Getting started

## Install

```bash
pip install -e . --no-deps
pip install unblock_requests beautifulsoup4   # runtime deps
```

`datasets` is only needed if you load the exported JSONL with the HF library.

## First fetch

```python
import pytvtropes

pytvtropes.set_delay(1.0)              # polite default; seconds between requests
trope = pytvtropes.get_trope("ChekhovsGun")

print(trope.id)                        # "Main/ChekhovsGun"
print(trope.name)                      # "Chekhov's Gun"
print(trope.description[:80])
print(len(trope.examples), "examples")
```

`get_trope` accepts:

- a bare WikiWord, such as `"ChekhovsGun"` (assumes the `Main` namespace),
- a namespaced id, such as `"Main/ChekhovsGun"`,
- a full URL, such as `"https://tvtropes.org/pmwiki/pmwiki.php/Main/ChekhovsGun"`.

## Fetch a work

```python
work = pytvtropes.get_work("Film/Inception")
print(work.media)                      # "Film"
print(work.tropes[:5])                 # ['Main/...', ...]
```

`get_work` needs a namespace (bare titles are ambiguous on TVTropes).

## Offline parsing

If you already have the HTML (e.g. a cached page), parse it without the network:

```python
from pytvtropes import parse_trope
trope = parse_trope(html, "ChekhovsGun")
```

---
[Home](index.md) · [Data models →](models.md)
