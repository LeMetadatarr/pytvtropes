"""Fetch and parse TVTropes trope pages into :class:`Trope` objects."""
from __future__ import annotations

import re
from typing import Optional

from pytvtropes import _parse
from pytvtropes._clean import slug_to_title
from pytvtropes.models import Example, Trope
from pytvtropes.transport import BASE_URL, PageNotFound, TVTropesError, get_html

_WIKIWORD = re.compile(r"^[A-Za-z0-9]+$")


def trope_path(page: str, namespace: str = "Main") -> str:
    """PmWiki path for a trope page."""
    return f"/pmwiki/pmwiki.php/{namespace}/{page}"


def trope_url(page: str, namespace: str = "Main") -> str:
    return f"{BASE_URL}{trope_path(page, namespace)}"


def parse_trope(html: str, page: str, namespace: str = "Main") -> Trope:
    """Parse trope-page HTML into a populated :class:`Trope`.

    ``page`` / ``namespace`` identify the page (used to build the id and URL);
    the title comes from the document where available.
    """
    _parse.require_article(html, namespace, page)
    tid = Trope.make_id(namespace, page)
    name = _parse.parse_title(html) or slug_to_title(page)
    description, related = _parse.parse_description(html)
    raw_examples, media_types = _parse.parse_examples(html, tid)
    if not description and not raw_examples:
        raise TVTropesError(f"{tid}: no description and no examples in the page")

    examples = [
        Example(
            trope_id=tid,
            work_id=e["work_id"],
            work_title=e["work_title"],
            media=e["media"],
            text=e["text"],
        )
        for e in raw_examples
    ]

    return Trope(
        id=tid,
        name=name,
        namespace=namespace,
        page=page,
        url=trope_url(page, namespace),
        description=description,
        related=related,
        examples=examples,
        media_types=media_types,
    )


def get_laconic(page: str, namespace: str = "Main") -> str:
    """Fetch the ``Laconic/...`` one-liner for a trope.

    TVTropes maintains a ``Laconic`` namespace where each trope has a one-
    sentence summary, e.g. ``Laconic/ChekhovsGun``.  Returns the summary
    string, or an empty string if the page does not exist (HTTP 404, or the "no article" text).

    Args:
        page:      WikiWord trope slug (e.g. ``"ChekhovsGun"``), or its
                   ``Main/`` or ``Laconic/`` id.
        namespace: Ignored — laconic pages live in the ``Laconic`` namespace;
                   the argument exists for API symmetry.
    """
    prefix, _, page = page.rpartition("/")
    if prefix not in ("", "Main", "Laconic"):
        raise ValueError(f"not a trope name: {prefix}/{page}")
    try:
        html = get_html(trope_path(page, "Laconic"))
    except Exception as exc:
        response = getattr(exc, "response", None)
        if response is None or response.status_code != 404:
            raise
        return ""
    try:
        _parse.require_article(html, "Laconic", page)
        return _parse.parse_laconic(html)
    except PageNotFound:
        return ""


def get_trope(page: str, namespace: str = "Main") -> Trope:
    """Fetch ``<namespace>/<page>`` and return a populated :class:`Trope`.

    Accepts a bare WikiWord (``"ChekhovsGun"``), a ``"Namespace/Page"`` id, or
    a full URL.
    """
    if page.startswith("http"):
        url = page
        parsed = _parse.link_to_id(url)
        if parsed:
            namespace, page = parsed
        html = get_html(url)
        return parse_trope(html, page, namespace)
    if "/" in page:
        namespace, page = page.split("/", 1)
    html = get_html(trope_path(page, namespace))
    return parse_trope(html, page, namespace)
