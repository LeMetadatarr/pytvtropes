"""Offline, fixture-based parser tests (no network)."""
from pytvtropes import dataset
from pytvtropes._clean import clean, slug_to_title
from pytvtropes.ids import trope_to_extra
from pytvtropes.trope import parse_trope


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
        assert "/" in ex.work_id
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
