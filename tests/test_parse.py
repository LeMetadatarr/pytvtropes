"""Offline, fixture-based parser tests (no network)."""
from pytvtropes import dataset
from pytvtropes._clean import clean, slug_to_title
from pytvtropes._parse import parse_laconic, parse_redirect_target
from pytvtropes.ids import trope_to_extra
from pytvtropes.search import SearchResult, _parse_search_html
from pytvtropes.trope import parse_trope
from pytvtropes.work import parse_work


def test_slug_to_title():
    assert slug_to_title("ChekhovsGun") == "Chekhovs Gun"
    assert slug_to_title("BackToTheFuture") == "Back To The Future"


def test_clean_strips_tags_and_entities():
    assert clean("<em>a&amp;b</em>\xa0 c") == "a&b c"


def test_parse_trope_core_fields(chekhovs_gun_html):
    t = parse_trope(chekhovs_gun_html, "ChekhovsGun")
    assert t.id == "Main/ChekhovsGun"
    assert t.namespace == "Main"
    assert t.name == "Chekhov's Gun"
    assert t.url.endswith("/pmwiki/pmwiki.php/Main/ChekhovsGun")
    assert "rifle" in t.description.lower()


def test_parse_trope_related_are_main_tropes(chekhovs_gun_html):
    t = parse_trope(chekhovs_gun_html, "ChekhovsGun")
    assert t.related, "expected related tropes"
    assert all(r.startswith("Main/") for r in t.related)


def test_parse_trope_examples(chekhovs_gun_html):
    t = parse_trope(chekhovs_gun_html, "ChekhovsGun")
    assert len(t.examples) >= 10
    for ex in t.examples:
        assert ex.trope_id == "Main/ChekhovsGun"
        assert "/" in ex.work_id or not ex.work_id  # an example can cite no work
        assert not ex.work_id.startswith("Main/")  # works, not tropes
    assert t.media_types
    # works property dedupes
    assert len(t.works) <= len(t.examples)


def test_ids_anchor(chekhovs_gun_html):
    t = parse_trope(chekhovs_gun_html, "ChekhovsGun")
    extra = trope_to_extra(t)
    assert extra["tvtropes_id"] == "Main/ChekhovsGun"
    assert extra["tvtropes_trope_name"] == "Chekhov's Gun"


def test_dataset_rows(chekhovs_gun_html, tmp_path):
    t = parse_trope(chekhovs_gun_html, "ChekhovsGun")
    counts = dataset.export_all([t], str(tmp_path))
    assert counts["tropes"] == 1
    assert counts["trope_examples"] == len(t.examples)
    assert (tmp_path / "tropes.jsonl").exists()
    assert (tmp_path / "trope_examples.jsonl").exists()
    rows = dataset.example_rows(t)
    assert set(rows[0]) == {"trope", "work", "work_title", "media", "text"}


# --- Work page ---


def test_parse_work_title(inception_html):
    w = parse_work(inception_html, "Inception", "Film")
    assert w.id == "Film/Inception"
    assert w.title == "Inception"
    assert w.namespace == "Film"


def test_parse_work_description(inception_html):
    w = parse_work(inception_html, "Inception", "Film")
    assert w.description
    assert "nolan" in w.description.lower() or "dream" in w.description.lower()


def test_parse_work_tropes(inception_html):
    w = parse_work(inception_html, "Inception", "Film")
    assert len(w.tropes) >= 50
    assert all(t.startswith("Main/") for t in w.tropes)
    # no duplicates
    assert len(w.tropes) == len(set(w.tropes))


# --- Laconic page ---


def test_parse_laconic(laconic_chekhovs_gun_html):
    text = parse_laconic(laconic_chekhovs_gun_html)
    assert text
    # should be a short summary, not the full article
    assert len(text) < 300
    assert "story" in text.lower() or "object" in text.lower() or "later" in text.lower()


# --- Search ---


def test_parse_search_html_count(search_chekhov_gun_html):
    results = _parse_search_html(search_chekhov_gun_html)
    assert len(results) >= 5


def test_parse_search_html_first_result(search_chekhov_gun_html):
    results = _parse_search_html(search_chekhov_gun_html)
    first = results[0]
    assert first.namespace == "Main"
    assert first.page == "ChekhovsGun"
    assert "chekhov" in first.title.lower()
    assert first.url.endswith("/pmwiki/pmwiki.php/Main/ChekhovsGun")
    assert first.tvtropes_id == "Main/ChekhovsGun"


def test_parse_search_html_snippets(search_chekhov_gun_html):
    results = _parse_search_html(search_chekhov_gun_html)
    # most results should have a snippet
    with_snippets = [r for r in results if r.snippet]
    assert len(with_snippets) >= 5


def test_search_result_dataclass():
    r = SearchResult(title="Chekhov's Gun", url="https://tvtropes.org/pmwiki/pmwiki.php/Main/ChekhovsGun",
                     snippet="test", namespace="Main", page="ChekhovsGun")
    assert r.tvtropes_id == "Main/ChekhovsGun"


def test_search_empty_html():
    # No GCSE results injected -> empty list, no crash
    results = _parse_search_html("<html><body><div id='main-article'></div></body></html>")
    assert results == []
