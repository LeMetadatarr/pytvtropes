"""Live smoke test — hits tvtropes.org. Run with ``pytest -m live``."""
import os

import pytest

import pytvtropes
from pytvtropes.search import search


@pytest.mark.live
def test_live_get_trope():
    pytvtropes.set_delay(1.0)
    t = pytvtropes.get_trope("ChekhovsGun")
    assert t.id == "Main/ChekhovsGun"
    assert t.description
    assert t.examples
    extra = pytvtropes.trope_to_extra(t)
    assert extra["tvtropes_id"] == "Main/ChekhovsGun"


@pytest.mark.live
def test_live_get_work():
    pytvtropes.set_delay(1.0)
    w = pytvtropes.get_work("Film/Inception")
    assert w.id == "Film/Inception"
    assert w.title == "Inception"
    assert len(w.tropes) >= 50


@pytest.mark.live
def test_live_get_laconic():
    pytvtropes.set_delay(1.0)
    text = pytvtropes.get_laconic("ChekhovsGun")
    assert text
    assert len(text) < 500


@pytest.mark.live
def test_live_search_with_flaresolverr():
    """Requires PYTVTROPES_FLARESOLVERR_URL to be set."""
    fs_url = os.environ.get("PYTVTROPES_FLARESOLVERR_URL")
    if not fs_url:
        pytest.skip("PYTVTROPES_FLARESOLVERR_URL not set")
    results = search("chekhov gun", flaresolverr_url=fs_url)
    assert len(results) >= 5
    ids = [r.tvtropes_id for r in results]
    assert "Main/ChekhovsGun" in ids


@pytest.mark.live
def test_live_search_no_flaresolverr_returns_empty():
    """Without FlareSolverr the search page has no rendered results."""
    results = search("chekhov gun", flaresolverr_url=None)
    # May return empty or results depending on environment; must not raise
    assert isinstance(results, list)
