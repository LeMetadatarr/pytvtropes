"""An error or a changed page raises; it is never an empty result."""
import pytest
import requests

import pytvtropes
from pytvtropes import TVTropesError, _parse, transport

ARTICLE = "<html><title>X - TV Tropes</title><div id='main-article'>{}</div></html>"
LINK = "<a class='twikilink' href='/pmwiki/pmwiki.php/Main/{0}'>{0}</a>"
CHALLENGE = "<html><title>Just a moment...</title></html>"


class Session:
    def __init__(self, body, status=200):
        self.body, self.status, self.asked = body, status, []

    def get(self, url, **kwargs):
        self.asked.append((url, kwargs))
        resp = requests.Response()
        resp.status_code, resp._content, resp.encoding = self.status, self.body.encode(), "utf-8"
        return resp


@pytest.fixture
def serve(monkeypatch):
    def _serve(body, status=200):
        session = Session(body, status)
        monkeypatch.setattr(transport, "get_session", lambda: session)
        monkeypatch.setattr(transport, "_min_delay", 0)
        monkeypatch.delenv("PYTVTROPES_FLARESOLVERR_URL", raising=False)
        return session

    return _serve


@pytest.mark.parametrize("status", [403, 429, 500])
def test_laconic_raises_on_a_refused_request(serve, status):
    serve("", status)
    with pytest.raises(requests.HTTPError):
        pytvtropes.get_laconic("Gun")


def test_laconic_raises_on_a_network_failure(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError("down")

    monkeypatch.setattr("pytvtropes.trope.get_html", fail)
    with pytest.raises(requests.ConnectionError):
        pytvtropes.get_laconic("Gun")


def test_laconic_of_a_missing_page_is_empty(serve):
    serve("", 404)
    assert pytvtropes.get_laconic("Gun") == ""


@pytest.mark.parametrize("name", ["Gun", "Main/Gun", "Laconic/Gun"])
def test_laconic_takes_a_name_or_an_id(serve, name):
    session = serve(ARTICLE.format("<p>Short.</p>"))
    assert pytvtropes.get_laconic(name) == "Short."
    assert session.asked[0][0].endswith("/pmwiki.php/Laconic/Gun")


def test_laconic_refuses_another_namespace():
    with pytest.raises(ValueError):
        pytvtropes.get_laconic("Film/Inception")


def test_index_takes_an_id(serve):
    session = serve(ARTICLE.format(LINK.format("Gun")))
    assert pytvtropes.list_index("Main/Tropes") == [("Main", "Gun")]
    assert session.asked[0][0].endswith("/pmwiki.php/Main/Tropes")


CALLS = {
    "trope": lambda: pytvtropes.get_trope("Gun"),
    "work": lambda: pytvtropes.get_work("Film/Inception"),
    "laconic": lambda: pytvtropes.get_laconic("Gun"),
    "index": lambda: pytvtropes.list_index("Tropes"),
}


@pytest.mark.parametrize("page", [CHALLENGE, ARTICLE.format("<div>new layout</div>")], ids=["challenge", "layout"])
@pytest.mark.parametrize("call", CALLS)
def test_a_page_that_cannot_be_read_raises(serve, call, page):
    serve(page)
    with pytest.raises(TVTropesError):
        CALLS[call]()


def test_each_request_has_a_timeout(serve):
    session = serve(ARTICLE.format("<p>Short.</p>"))
    pytvtropes.get_laconic("Gun")
    session.timeout = 5
    pytvtropes.get_laconic("Gun")
    pytvtropes.get_html("/x", timeout=2)
    assert [kwargs["timeout"] for _, kwargs in session.asked] == [30, 5, 2]


@pytest.mark.parametrize("after", ["<ul><li>x</li></ul><p>After.</p>",
                                   "<div class='folderlabel'>Film</div><div class='folder'></div><p>After.</p>",
                                   "<div><ul><li>x</li></ul></div><p>After.</p>", "<p><ul></ul></p><p>After.</p>"],
                         ids=["list", "folders", "nested list", "list in a paragraph"])
def test_description_ends_at_the_first_list(after):
    assert _parse.parse_description(ARTICLE.format("<p>Lead.</p>" + after))[0] == "Lead."


def test_search_without_a_rendered_result_raises(serve):
    serve("<html><div class='gcse-search'></div></html>")
    with pytest.raises(TVTropesError):
        pytvtropes.search("gun")


def test_search_without_a_hit_is_empty(serve):
    serve("<div class='gsc-result gs-no-results-result'><div class='gs-snippet'>No Results</div></div>")
    assert pytvtropes.search("gun") == []


@pytest.mark.parametrize("reply", [{"status": "error", "message": "timeout"},
                                   {"status": "ok", "solution": {"status": 403, "response": "no"}}],
                         ids=["solver error", "refused"])
def test_search_raises_when_the_solver_fails(monkeypatch, reply):
    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return reply

    monkeypatch.setattr(requests, "post", lambda *a, **kw: Reply())
    with pytest.raises(TVTropesError, match="FlareSolverr"):
        pytvtropes.search("gun", flaresolverr_url="http://solver")
