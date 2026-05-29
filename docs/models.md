# Data models

All models are plain `@dataclass`es in `pytvtropes.models`. Each has an
`as_dict` property for JSON serialisation.

## `Trope`

A narrative-device page (`Main/<Page>`).

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `str` | canonical `tvtropes_id`, e.g. `Main/ChekhovsGun` |
| `name` | `str` | human-readable name |
| `namespace` | `str` | normally `"Main"` |
| `page` | `str` | WikiWord slug |
| `url` | `str` | canonical page URL |
| `description` | `str` | lead definition paragraphs, tags stripped |
| `related` | `list[str]` | other `Main/...` trope ids linked in the lead |
| `examples` | `list[Example]` | edges to works |
| `media_types` | `list[str]` | media folders present on the page |

Helpers: `Trope.make_id(ns, page)`, `trope.works` (distinct cited work ids),
`trope.as_dict`.

## `Work`

A media work page (`<Namespace>/<Page>`).

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `str` | canonical `tvtropes_id`, e.g. `Film/Inception` |
| `title` | `str` | display title |
| `namespace` | `str` | encodes the medium (`Film`, `Literature`, …) |
| `page` | `str` | WikiWord slug |
| `url` | `str` | canonical page URL |
| `media` | `str` | human media label inferred from the namespace |
| `description` | `str` | lead paragraphs (when fetched) |
| `tropes` | `list[str]` | trope ids referenced on the page |

## `Example`

An edge in the cross-reference graph.

| Field | Type | Notes |
| --- | --- | --- |
| `trope_id` | `str` | source trope id |
| `work_id` | `str` | cited work id |
| `work_title` | `str` | work title as rendered |
| `media` | `str` | media-type folder (`""` if un-foldered) |
| `text` | `str` | free-text gloss of how the work uses the trope |
