# Public API

Everything below is importable directly from `pytvtropes`.

## Fetching

### `get_trope(page, namespace="Main") -> Trope`
Fetch and parse a trope page. `page` may be a WikiWord, a `Namespace/Page` id,
or a full URL. Returns a populated `Trope` including its `examples`.

### `get_work(page, namespace="") -> Work`
Fetch and parse a work page. Requires a namespace (via `Namespace/Page`, the
`namespace` argument, or a URL). Returns a `Work` with its referenced `tropes`.

### `parse_trope(html, page, namespace="Main") -> Trope`
### `parse_work(html, page, namespace) -> Work`
Parse already-fetched HTML offline (no network). Used by the fixture tests.

## Enumeration

### `list_index(page="Tropes", namespace="Main") -> list[tuple[str, str]]`
Return `(namespace, page)` pairs of `Main/...` links on an index page.

### `iter_tropes(seeds=None) -> Iterator[tuple[str, str]]`
Yield distinct `(namespace, page)` trope ids across the seed index pages. See
[enumeration.md](enumeration.md).

## External ID converters

### `trope_to_extra(trope) -> dict`
### `work_to_extra(work) -> dict`
Serialise a model into a flat `tvtropes_*` key-value dict, anchored on
`tvtropes_id`. Keys are documented in `pytvtropes/ids.py`.

## Dataset export

### `export_jsonl(tropes, path, config="tropes") -> int`
Write one config (`"tropes"` or `"trope_examples"`) as JSONL. Returns the row count.

### `export_all(tropes, out_dir) -> dict[str, int]`
Write both configs plus `manifest.json`. Returns `{config: row_count}`.

## Transport controls

### `set_delay(seconds)`
Minimum delay between requests (default 1.0 s).

### `use_requests(enabled=True)`
Force the plain `requests` backend (useful for offline test recording).

### `reset_session()`
Drop the cached HTTP session.

### `get_html(path, **kwargs) -> str`
Low-level GET of a page path or URL.

---
[← Models](models.md) · [Home](index.md) · [Enumeration →](enumeration.md)
