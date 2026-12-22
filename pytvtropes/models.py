"""Typed data models for tvtropes.org objects.

The TVTropes narrative-knowledge graph has three entities:

* :class:`Trope` — a narrative device page (``Main/<Trope>``) with a name,
  namespace, description text, and outgoing cross-references.
* :class:`Work` — a media work page (``<Namespace>/<Work>``) referenced as an
  example of one or more tropes.
* :class:`Example` — an edge ``(trope, work, media)`` in the cross-reference
  graph, plus the example's free-text gloss.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


def _tvtropes_id(namespace: str, page: str) -> str:
    """Canonical TVTropes id: ``<Namespace>/<Page>`` (WikiWord slug)."""
    return f"{namespace}/{page}"


@dataclass
class Example:
    """A single trope<->work cross-reference edge.

    Attributes:
        trope_id:   ``<Namespace>/<Page>`` of the trope (usually ``Main/...``).
        work_id:    ``<Namespace>/<Page>`` of the cited work; ``""`` for an
                    example with no wiki link.
        work_title: Display title of the work as rendered on the page.
        media:      The media-type folder the example sat under
                    (e.g. ``"Film"``, ``"Western Animation"``); ``""`` if the
                    page was not foldered.
        text:       The free-text gloss describing how the work uses the trope.
    """

    trope_id: str
    work_id: str
    work_title: str = ""
    media: str = ""
    text: str = ""

    @property
    def as_dict(self) -> dict:
        return {
            "trope": self.trope_id,
            "work": self.work_id,
            "work_title": self.work_title,
            "media": self.media,
            "text": self.text,
        }


@dataclass
class Trope:
    """A trope (narrative-device) page.

    Attributes:
        id:          Canonical ``<Namespace>/<Page>`` (the ``tvtropes_id``).
        name:        Human-readable trope name.
        namespace:   PmWiki namespace; normally ``"Main"`` for tropes.
        page:        WikiWord page slug.
        url:         Canonical page URL.
        description: Lead paragraphs (the trope definition), tags stripped.
        related:     Other ``Main/...`` trope ids linked from the description.
        examples:    Extracted :class:`Example` edges to works.
        media_types: Distinct media-type folders present on the page.
    """

    id: str
    name: str
    namespace: str = "Main"
    page: str = ""
    url: str = ""
    description: str = ""
    related: List[str] = field(default_factory=list)
    examples: List[Example] = field(default_factory=list)
    media_types: List[str] = field(default_factory=list)

    @classmethod
    def make_id(cls, namespace: str, page: str) -> str:
        return _tvtropes_id(namespace, page)

    @property
    def works(self) -> List[str]:
        """Distinct work ids cited as examples of this trope."""
        seen: List[str] = []
        for ex in self.examples:
            if ex.work_id and ex.work_id not in seen:
                seen.append(ex.work_id)
        return seen

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "namespace": self.namespace,
            "page": self.page,
            "url": self.url,
            "description": self.description,
            "related": self.related,
            "media_types": self.media_types,
            "examples": [e.as_dict for e in self.examples],
        }


@dataclass
class Work:
    """A media work referenced on TVTropes.

    Attributes:
        id:          Canonical ``<Namespace>/<Page>`` (the ``tvtropes_id``).
        title:       Display title.
        namespace:   PmWiki namespace (e.g. ``"Film"``, ``"Literature"``).
        page:        WikiWord page slug.
        url:         Canonical page URL.
        media:       Inferred media type from the namespace.
        description: Lead paragraphs of the work page, if fetched.
        tropes:      Trope ids the work is associated with, if fetched.
    """

    id: str
    title: str
    namespace: str = ""
    page: str = ""
    url: str = ""
    media: str = ""
    description: str = ""
    tropes: List[str] = field(default_factory=list)

    @classmethod
    def make_id(cls, namespace: str, page: str) -> str:
        return _tvtropes_id(namespace, page)

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "namespace": self.namespace,
            "page": self.page,
            "url": self.url,
            "media": self.media,
            "description": self.description,
            "tropes": self.tropes,
        }
