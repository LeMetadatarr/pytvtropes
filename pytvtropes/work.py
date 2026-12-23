"""Fetch and parse TVTropes work pages into :class:`Work` objects."""
from __future__ import annotations

from pytvtropes import _parse
from pytvtropes._clean import slug_to_title
from pytvtropes._media import media_for_namespace
from pytvtropes.models import Work
from pytvtropes.transport import BASE_URL, TVTropesError, get_html


def work_path(page: str, namespace: str) -> str:
    return f"/pmwiki/pmwiki.php/{namespace}/{page}"


def work_url(page: str, namespace: str) -> str:
    return f"{BASE_URL}{work_path(page, namespace)}"


def parse_work(html: str, page: str, namespace: str) -> Work:
    """Parse work-page HTML into a populated :class:`Work`."""
    _parse.require_article(html, namespace, page)
    wid = Work.make_id(namespace, page)
    title = _parse.parse_title(html) or slug_to_title(page)
    description, _related = _parse.parse_description(html)
    tropes = _parse.parse_work_tropes(html)
    if not description and not tropes:
        raise TVTropesError(f"{wid}: no description and no tropes in the page")
    return Work(
        id=wid,
        title=title,
        namespace=namespace,
        page=page,
        url=work_url(page, namespace),
        media=media_for_namespace(namespace),
        description=description,
        tropes=tropes,
    )


def get_work(page: str, namespace: str = "") -> Work:
    """Fetch a work page and return a populated :class:`Work`.

    Accepts a ``"Namespace/Page"`` id or a full URL.  A bare page with no
    namespace is ambiguous on TVTropes, so a namespace is required unless an
    id or URL is given.
    """
    if page.startswith("http"):
        url = page
        parsed = _parse.link_to_id(url)
        if parsed:
            namespace, page = parsed
        html = get_html(url)
        return parse_work(html, page, namespace)
    if "/" in page:
        namespace, page = page.split("/", 1)
    if not namespace:
        raise ValueError("work pages require a namespace, e.g. 'Film/Inception'")
    html = get_html(work_path(page, namespace))
    return parse_work(html, page, namespace)
