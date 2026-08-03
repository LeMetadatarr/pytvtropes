"""Offline tests for get_trope / get_work path resolution (no network).

Regression coverage for a bug where passing a full URL corrupted the fetch
target: after extracting (namespace, page) from the URL for id-building, the
code re-used the now-overwritten ``page`` variable as the fetch argument
instead of the original URL, producing a malformed host
(``https://tvtropes.orgChekhovsGun``) instead of the real page URL.
"""
from unittest.mock import patch

from pytvtropes import trope as trope_mod
from pytvtropes import work as work_mod


def test_get_trope_full_url_fetches_original_url(chekhovs_gun_html):
    url = "https://tvtropes.org/pmwiki/pmwiki.php/Main/ChekhovsGun"
    with patch.object(trope_mod, "get_html", return_value=chekhovs_gun_html) as m:
        t = trope_mod.get_trope(url)
    m.assert_called_once_with(url)
    assert t.id == "Main/ChekhovsGun"
    assert t.namespace == "Main"
    assert t.page == "ChekhovsGun"


def test_get_trope_bare_wikiword_fetches_path(chekhovs_gun_html):
    with patch.object(trope_mod, "get_html", return_value=chekhovs_gun_html) as m:
        t = trope_mod.get_trope("ChekhovsGun")
    m.assert_called_once_with("/pmwiki/pmwiki.php/Main/ChekhovsGun")
    assert t.id == "Main/ChekhovsGun"


def test_get_trope_namespace_slash_page(chekhovs_gun_html):
    with patch.object(trope_mod, "get_html", return_value=chekhovs_gun_html) as m:
        t = trope_mod.get_trope("Main/ChekhovsGun")
    m.assert_called_once_with("/pmwiki/pmwiki.php/Main/ChekhovsGun")
    assert t.namespace == "Main"
    assert t.page == "ChekhovsGun"


def test_get_work_full_url_fetches_original_url(inception_html):
    url = "https://tvtropes.org/pmwiki/pmwiki.php/Film/Inception"
    with patch.object(work_mod, "get_html", return_value=inception_html) as m:
        w = work_mod.get_work(url)
    m.assert_called_once_with(url)
    assert w.id == "Film/Inception"
    assert w.namespace == "Film"
    assert w.page == "Inception"


def test_get_work_namespace_slash_page(inception_html):
    with patch.object(work_mod, "get_html", return_value=inception_html) as m:
        w = work_mod.get_work("Film/Inception")
    m.assert_called_once_with("/pmwiki/pmwiki.php/Film/Inception")
    assert w.id == "Film/Inception"


def test_get_work_missing_namespace_raises():
    import pytest

    with pytest.raises(ValueError):
        work_mod.get_work("Inception")
