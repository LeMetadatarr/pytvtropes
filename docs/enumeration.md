# Enumerating tropes

TVTropes has no flat sitemap of every trope, but it organizes them under
**index pages**, which are themselves `Main/...` pages that link to many
tropes (and to sub-indexes). `pytvtropes` uses these for polite, structured
discovery instead of blind crawling.

## Listing one index

```python
import pytvtropes

for namespace, page in pytvtropes.list_index("Tropes"):
    print(f"{namespace}/{page}")
```

`list_index` returns the `Main/...` links found in an index page's article
body. The default page `Main/Tropes` is the master index and links to the major
sub-indexes (`NarrativeTropes`, `GenreTropes`, `MediaTropes`, …).

## Walking the seeds

```python
seen = list(pytvtropes.iter_tropes())
print(len(seen), "trope/sub-index ids discovered")
```

`iter_tropes` does a **shallow, single-level** walk across the built-in
`SEED_INDEXES` and de-duplicates. It deliberately does not recurse into every
sub-index, which keeps request volume bounded. To go deeper, feed discovered
slugs back in as seeds:

```python
from pytvtropes.index import iter_tropes
first = [p for _, p in iter_tropes()]
deeper = list(iter_tropes(seeds=first[:20]))
```

Always keep `set_delay` at a polite value (at least 1 s) when enumerating, and
respect the site's terms. See `PROVENANCE.md`.

---
[← API](api.md) · [Home](index.md) · [Dataset export →](dataset.md)
