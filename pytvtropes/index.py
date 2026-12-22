"""Enumerate trope pages via TVTropes index / category pages.

TVTropes organises tropes under index pages (themselves ``Main/...`` pages
that link to many tropes), e.g. ``Main/Tropes`` (the master index),
``Main/NarrativeTropes``, ``Main/GenreTropes``.  These give a polite,
structured way to discover trope slugs without crawling blindly.
"""
from __future__ import annotations

from typing import Iterator, List, Tuple

from pytvtropes import _parse
from pytvtropes.transport import TVTropesError, get_html

#: A few well-known top-level index pages to seed enumeration from.
SEED_INDEXES = [
    "Tropes",
    "NarrativeTropes",
    "GenreTropes",
    "MediaTropes",
    "TopicalTropes",
    "OlderThanTheyThink",
]


def index_path(page: str, namespace: str = "Main") -> str:
    return f"/pmwiki/pmwiki.php/{namespace}/{page}"


def list_index(page: str = "Tropes", namespace: str = "Main") -> List[Tuple[str, str]]:
    """Return ``(namespace, page)`` pairs linked from an index page.

    By default lists ``Main/...`` links (tropes / sub-indexes).
    """
    if "/" in page:
        namespace, page = page.split("/", 1)
    html = get_html(index_path(page, namespace))
    _parse.require_article(html, namespace, page)
    links = _parse.parse_index_links(html, namespace="Main")
    if not links:
        raise TVTropesError(f"{namespace}/{page}: no trope link in the index")
    return links


def iter_tropes(seeds: List[str] = None) -> Iterator[Tuple[str, str]]:
    """Yield distinct ``(namespace, page)`` trope ids across seed indexes.

    A shallow, single-level walk over the seed index pages — it does not
    recurse into every sub-index, keeping request volume bounded.  Callers
    that want a deeper crawl can pass their own discovered slugs back in as
    seeds.
    """
    seeds = seeds or SEED_INDEXES
    seen = set()
    for seed in seeds:
        for ns, page in list_index(seed):
            key = (ns, page)
            if key not in seen:
                seen.add(key)
                yield key
