"""HTML parsing helpers for tvtropes.org PmWiki pages.

Parsing strategy
----------------
Every PmWiki page wraps its content in ``<div id="main-article"> ... </article>``.
Within that block:

* The page **title** comes from ``<title>`` (``"Name (Namespace) - TV Tropes"``)
  or the ``wrapped_title`` span.
* The **description** is the run of lead ``<p>`` paragraphs *before* the first
  example folder / example list.
* **Examples** live under media-type folders: a ``<div class="folderlabel">``
  giving the media name, followed by a ``<div class="folder">`` whose top-level
  ``<li>`` items each cite a work via the first ``<a class="twikilink">``.
* **Cross-references** (related tropes) are ``Main/...`` twikilinks in the lead.

The parser uses BeautifulSoup so nested folder lists are handled structurally
rather than with brittle regex over deeply nested markup.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

from pytvtropes._clean import clean
from pytvtropes.transport import PageNotFound, TVTropesError

_LINK_RE = re.compile(r"/pmwiki/pmwiki\.php/([^/]+)/([^/?#]+)")

# Text that the site can serve with status 200 in place of an article. The
# wording is not verified against the live site.
_NO_ARTICLE = re.compile(r"(we (don['’]t|do not) have an article|there is no article) "
                         r"(?P<bare>(by|with) (that|this) (name|title))?(?(bare)|named)", re.I)
_BLOCKED = re.compile(r"you (have been|are) (temporarily )?(blocked|banned)|access (to this (page|site) )?(is |has been )?denied"
                      r"|too many requests|unusual traffic|verify (that )?you are (a )?human", re.I)
_EXAMPLES_HEADING = re.compile(r"\bexamples?\b", re.I)
_WORK_PAGE_HEADING = re.compile(r"\bexamples?\b|\btropes\b", re.I)


def _soup(html: str):
    from bs4 import BeautifulSoup

    return BeautifulSoup(html, "html.parser")


def parse_title(html: str) -> str:
    """Extract the human-readable page title from ``<title>``."""
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    if not m:
        return ""
    raw = clean(m.group(1))
    raw = re.sub(r"\s*-\s*TV Tropes\s*$", "", raw)
    # Drop a trailing "(Namespace)" qualifier; the namespace is tracked apart.
    raw = re.sub(r"\s*\([^()]+\)\s*$", "", raw).strip()
    return raw


def link_to_id(href: str) -> Optional[Tuple[str, str]]:
    """``/pmwiki/pmwiki.php/Film/BackToTheFuture`` -> ``("Film", "BackToTheFuture")``."""
    m = _LINK_RE.search(href or "")
    if not m:
        return None
    return m.group(1), m.group(2)


def _article_node(html: str):
    soup = _soup(html)
    node = soup.find(id="main-article")
    text = " ".join((node or soup).get_text(" ").split())
    # the article markup of the site marks a real page, whatever its words say
    if (node is None or "article-content" not in node.get("class", [])) and _BLOCKED.search(text):
        raise TVTropesError(f"the site refused the request: {text[:200]}")
    if node is None:
        raise TVTropesError("the page has no article")
    return node


def _names(text: str, title: str) -> bool:
    """Whether the first words of *text* are *title*, without spaces and marks."""
    found, title = "", re.sub(r"\W", "", title).lower()
    for word in text.split():
        found += re.sub(r"\W", "", word).lower()
        if found == title or not title.startswith(found):
            break
    return found == title


def require_article(html: str, namespace: str, page: str) -> None:
    """Raise :class:`PageNotFound` when the article opens with "no article by
    that name", or with "no article named" and the requested title. The same
    words anywhere else are normal text."""
    text = " ".join(_article_node(html).get_text(" ").split())
    found = _NO_ARTICLE.match(text)
    if found and (found["bare"] or any(_names(text[found.end():], title)
                                       for title in (page, f"{namespace}/{page}"))):
        raise PageNotFound(f"the site has no article {namespace}/{page}")


def _is_folder(tag) -> bool:
    return bool({"folder", "folderlabel"} & set(tag.get("class", [])))


def _listed_items(node, heading) -> list:
    """The outer list items in a folder or under a heading that *heading* matches."""
    items, under = [], False
    for tag in node.find_all(["h1", "h2", "li"]):
        if tag.name != "li":
            under = bool(heading.search(tag.get_text()))
        elif not tag.find_parent("li") and (under or tag.find_parent("div", class_="folder")):
            items.append(tag)
    return items


def _first_wiki_link(item) -> Optional[Tuple[str, str]]:
    return next(filter(None, (link_to_id(a.get("href", "")) for a in item.find_all("a"))), None)


def parse_description(html: str) -> Tuple[str, List[str]]:
    """Return ``(description_text, related_main_trope_ids)``.

    The description is the paragraphs and lists before the first folder or
    section heading; related tropes are the distinct ``Main/...`` links in them.
    """
    node = _article_node(html)

    # cut the article at the first folder or heading
    stop = node.find(lambda t: t.name in ("h1", "h2") or _is_folder(t))
    while stop is not None and stop is not node:
        for later in list(stop.next_siblings):
            later.extract()
        parent = stop.parent
        if stop.name in ("h1", "h2") or _is_folder(stop):
            stop.extract()
        stop = parent

    paras: List[str] = []
    related: List[str] = []
    seen = set()

    for block in node.find_all(["p", "ul", "ol"]):
        if block.find_parent(["p", "ul", "ol"]):
            continue
        for a in block.find_all("a", class_="twikilink"):
            parsed = link_to_id(a.get("href", ""))
            if parsed and parsed[0] == "Main":
                rid = f"{parsed[0]}/{parsed[1]}"
                if rid not in seen:
                    seen.add(rid)
                    related.append(rid)
        items = [block] if block.name == "p" else block.find_all("li", recursive=False)
        txt = "\n".join(filter(None, (clean(item.decode_contents()) for item in items)))
        if txt:
            paras.append(txt)

    return "\n\n".join(paras), related


def _media_from_folder_label(label) -> str:
    return clean(label.get_text())


def parse_examples(html: str, trope_id: str) -> Tuple[List[dict], List[str]]:
    """Extract example edges from a trope page.

    Returns ``(examples, media_types)`` where each example is a dict with keys
    ``work_namespace``, ``work_page``, ``work_id``, ``work_title``, ``media``,
    ``text``.  ``media_types`` is the ordered distinct list of folder labels.

    Top-level ``<li>`` items inside a media folder are treated as one example
    per cited work; the first ``twikilink`` in the item is the work.  Items
    outside any folder (un-foldered pages) carry ``media=""``.  An item of a
    folder or of an examples heading with no wiki link is an example with an
    empty ``work_id``.
    """
    from bs4 import Tag

    node = _article_node(html)
    examples: List[dict] = []
    media_types: List[str] = []
    listed = _listed_items(node, _EXAMPLES_HEADING)
    listed_ids = {id(li) for li in listed}

    def emit(li: Tag, media: str) -> None:
        text = clean(li.decode_contents())
        ns = page = title = ""
        if _first_wiki_link(li) is None:
            if id(li) not in listed_ids or not text:
                return
        else:
            a = li.find("a", class_="twikilink")
            parsed = link_to_id(a.get("href", "")) if a else None
            # A leading Main/ link inside an example list is a trope reference,
            # not a work citation; skip it as an example edge.
            if not parsed or parsed[0] == "Main":
                return
            ns, page = parsed
            title = clean(a.get_text())
        examples.append(
            {
                "work_namespace": ns,
                "work_page": page,
                "work_id": f"{ns}/{page}" if ns else "",
                "work_title": title,
                "media": media,
                "text": text,
            }
        )

    folders = node.find_all("div", class_="folder")
    if folders:
        for folder in folders:
            label = folder.find_previous_sibling("div", class_="folderlabel")
            media = _media_from_folder_label(label) if label else ""
            if media and media not in media_types:
                media_types.append(media)
            top_ul = folder.find("ul", recursive=False) or folder.find("ul")
            if top_ul is None:
                continue
            for li in top_ul.find_all("li", recursive=False):
                emit(li, media)
    else:
        # Un-foldered page: take top-level list items in the article.
        for ul in node.find_all("ul", recursive=True):
            for li in ul.find_all("li", recursive=False):
                emit(li, "")

    works = (_first_wiki_link(li) for li in listed)
    if not any(e["work_id"] for e in examples) and any(link and link[0] != "Main" for link in works):
        raise TVTropesError(f"{trope_id}: no example can be read from the examples of the page")
    return examples, media_types


def parse_work_tropes(html: str) -> List[str]:
    """Trope ids (``Main/...``) referenced on a work page's example lists."""
    node = _article_node(html)
    seen: List[str] = []
    s = set()
    for a in node.find_all("a", class_="twikilink"):
        parsed = link_to_id(a.get("href", ""))
        if parsed and parsed[0] == "Main":
            tid = f"{parsed[0]}/{parsed[1]}"
            if tid not in s:
                s.add(tid)
                seen.append(tid)
    listed = _listed_items(node, _WORK_PAGE_HEADING)
    links = (link_to_id(a.get("href", "")) for li in listed for a in li.find_all("a", class_="twikilink"))
    if (any((_first_wiki_link(li) or ("",))[0] == "Main" for li in listed)
            and not any(link and link[0] == "Main" for link in links)):
        raise TVTropesError("no trope can be read from the examples of the page")
    return seen


def parse_laconic(html: str) -> str:
    """Return the brief laconic description from a ``Laconic/...`` page.

    Laconic pages have a single short paragraph describing the trope in one
    sentence.  Falls back to :func:`parse_description` when the article
    structure differs.
    """
    node = _article_node(html)
    for p in node.find_all("p", recursive=True):
        txt = clean(p.decode_contents())
        if txt:
            return txt
    raise TVTropesError("the laconic page has no text")


def parse_redirect_target(html: str) -> Optional[Tuple[str, str]]:
    """Return the ``(namespace, page)`` target if the page is a redirect.

    TVTropes redirect pages contain a ``<meta http-equiv="refresh">`` with a
    ``url=`` pointing at the canonical destination, or a single prominent link
    in the article to the canonical page.
    """
    # meta refresh redirect
    m = re.search(
        r'<meta[^>]+http-equiv=["\']refresh["\'][^>]+content=["\'][^"\']*url=([^"\']+)',
        html,
        re.I,
    )
    if m:
        return link_to_id(m.group(1))

    # Single-link article (soft redirect)
    node = _soup(html).find(id="main-article")
    if node:
        links = node.find_all("a", class_="twikilink")
        if len(links) == 1:
            return link_to_id(links[0].get("href", ""))
    return None


def parse_index_links(html: str, namespace: str = "Main") -> List[Tuple[str, str]]:
    """Return ``(namespace, page)`` pairs linked from an index/category page."""
    node = _article_node(html)
    out: List[Tuple[str, str]] = []
    seen = set()
    for a in node.find_all("a", class_="twikilink"):
        parsed = link_to_id(a.get("href", ""))
        if not parsed:
            continue
        if namespace and parsed[0] != namespace:
            continue
        if parsed not in seen:
            seen.add(parsed)
            out.append(parsed)
    return out
