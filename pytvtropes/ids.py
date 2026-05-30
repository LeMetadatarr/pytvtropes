"""Converters from pytvtropes models to flat ``extra`` key-value dicts.

These serialise pytvtropes data into a flat dict keyed by ``tvtropes_*``
strings so any metadata provider can attach TVTropes knowledge to a work or a
trope.  Every dict carries a canonical ``tvtropes_id`` anchor of the form
``<Namespace>/<Page>``.

Key namespaces
--------------
Trope:
    ``tvtropes_id``            — canonical ``Main/<Page>`` anchor
    ``tvtropes_trope_name``    — human-readable name
    ``tvtropes_namespace``
    ``tvtropes_url``
    ``tvtropes_description``   — lead definition text
    ``tvtropes_related``       — JSON array of related trope ids
    ``tvtropes_media_types``   — JSON array of media folders present
    ``tvtropes_example_count`` — number of example edges

Work:
    ``tvtropes_id``            — canonical ``<Namespace>/<Page>`` anchor
    ``tvtropes_work_title``
    ``tvtropes_namespace``
    ``tvtropes_url``
    ``tvtropes_media``
    ``tvtropes_trope_count``   — number of tropes cited on the work page
"""
from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pytvtropes.models import Trope, Work


def trope_to_extra(trope: "Trope") -> dict:
    """Convert a :class:`~pytvtropes.models.Trope` to an ``extra`` dict."""
    extra: dict = {
        "tvtropes_id": trope.id,
        "tvtropes_trope_name": trope.name,
        "tvtropes_namespace": trope.namespace,
        "tvtropes_url": trope.url or "",
    }
    if trope.description:
        extra["tvtropes_description"] = trope.description
    if trope.related:
        extra["tvtropes_related"] = json.dumps(trope.related)
    if trope.media_types:
        extra["tvtropes_media_types"] = json.dumps(trope.media_types)
    if trope.examples:
        extra["tvtropes_example_count"] = str(len(trope.examples))
    return extra


def work_to_extra(work: "Work") -> dict:
    """Convert a :class:`~pytvtropes.models.Work` to an ``extra`` dict."""
    extra: dict = {
        "tvtropes_id": work.id,
        "tvtropes_work_title": work.title,
        "tvtropes_namespace": work.namespace,
        "tvtropes_url": work.url or "",
    }
    if work.media:
        extra["tvtropes_media"] = work.media
    if work.tropes:
        extra["tvtropes_trope_count"] = str(len(work.tropes))
    return extra
