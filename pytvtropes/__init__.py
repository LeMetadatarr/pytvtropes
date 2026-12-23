"""pytvtropes — Python scraper / client for the tvtropes.org narrative graph.

TVTropes is a PmWiki cataloguing narrative devices (*tropes*) and the media
*works* that use them.  This client extracts structured metadata only — trope
definitions and the trope<->work cross-reference graph — never media files.

Public API
----------
* :func:`get_trope` — fetch a trope page into a :class:`Trope` (with examples).
* :func:`get_work` — fetch a work page into a :class:`Work`.
* :func:`list_index` / :func:`iter_tropes` — enumerate tropes via index pages.
* :mod:`pytvtropes.dataset` — :func:`export_jsonl` / :func:`export_all` for
  the HF-publishable ``tropes`` and ``trope_examples`` configs.
* :mod:`pytvtropes.ids` — flat ``extra`` dict converters anchored on
  ``tvtropes_id``.
"""
from pytvtropes.dataset import export_all, export_jsonl
from pytvtropes.ids import trope_to_extra, work_to_extra
from pytvtropes.index import iter_tropes, list_index
from pytvtropes.models import Example, Trope, Work
from pytvtropes.search import SearchResult, search
from pytvtropes.transport import PageNotFound, TVTropesError, get_html, reset_session, set_delay, use_requests
from pytvtropes.trope import get_laconic, get_trope, parse_trope
from pytvtropes.work import get_work, parse_work
from pytvtropes.version import __version__

__all__ = [
    "__version__",
    # models
    "Trope",
    "Work",
    "Example",
    # fetch
    "get_trope",
    "get_laconic",
    "get_work",
    "parse_trope",
    "parse_work",
    # search
    "search",
    "SearchResult",
    # enumerate
    "list_index",
    "iter_tropes",
    # dataset
    "export_jsonl",
    "export_all",
    # ids
    "trope_to_extra",
    "work_to_extra",
    # transport
    "set_delay",
    "reset_session",
    "use_requests",
    "get_html",
    "TVTropesError",
    "PageNotFound",
]
