# Dataset export

`pytvtropes.dataset` exports the narrative graph as **two HF-publishable,
streaming JSONL configs**. JSON Lines loads directly with
`datasets.load_dataset("json", ...)` and streams without holding the corpus in
memory.

## Configs

### `tropes`
One row per trope.

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | canonical `tvtropes_id` (`Main/ChekhovsGun`) |
| `name` | string | trope name |
| `namespace` | string | usually `Main` |
| `description` | string | lead definition text |
| `related` | list[string] | related trope ids |

### `trope_examples`
One row per cross-reference edge.

| Field | Type | Description |
| --- | --- | --- |
| `trope` | string | source trope id |
| `work` | string | cited work id |
| `work_title` | string | work display title |
| `media` | string | media-type folder (`""` if un-foldered) |
| `text` | string | gloss of how the work uses the trope |

## Exporting

```python
import pytvtropes

tropes = [pytvtropes.get_trope(p) for p in ("ChekhovsGun", "BrickJoke", "RedHerring")]

# both configs + manifest.json
counts = pytvtropes.export_all(tropes, "./tvtropes_data")
# {'tropes': 3, 'trope_examples': 128}

# or a single config
pytvtropes.export_jsonl(tropes, "tropes.jsonl", config="tropes")
pytvtropes.export_jsonl(tropes, "examples.jsonl", config="trope_examples")
```

## Loading with `datasets`

```python
from datasets import load_dataset

tropes = load_dataset("json", data_files="tvtropes_data/tropes.jsonl", split="train")
edges  = load_dataset("json", data_files="tvtropes_data/trope_examples.jsonl",
                      split="train", streaming=True)
```

## Provenance

TVTropes content is CC BY-NC-SA. Derived datasets are **non-commercial** and
must attribute the source (every record carries `id` / `tvtropes_id`). See
[`../PROVENANCE.md`](../PROVENANCE.md).

---
[← Enumeration](enumeration.md) · [Home](index.md) · [Transport →](transport.md)
