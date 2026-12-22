# Datasets
<!-- agent-hint
covers: how to write tropes to JSONL and what each row holds
source: pytvtropes/dataset.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: connection.md
-->

This page writes trope objects to JSONL files. The example uses [synthetic pages](fixtures/README.md).

## Terms

The [limits of the site](../README.md#limits-of-the-site) apply to each copy. The site sets `ai-train=no`, so do not train a model on the rows. Check the content licence on tvtropes.org before you make or publish a dataset.

## Example

```python
import pytvtropes

tropes = [pytvtropes.get_trope("ExampleTrope")]
print(pytvtropes.export_all(tropes, "tvtropes_data"))
with open("tvtropes_data/trope_examples.jsonl", encoding="utf-8") as rows:
    print(rows.readline().strip())
```

```text
{'tropes': 1, 'trope_examples': 2}
{"trope": "Main/ExampleTrope", "work": "Film/ExampleMovie", "work_title": "Example Movie", "media": "Film", "text": "Example Movie: an invented use."}
```

## Functions

| Call | Result |
| :--- | :--- |
| `export_jsonl(tropes, path, config="tropes")` | Writes one file and returns the number of rows |
| `export_all(tropes, out_dir)` | Writes both files and `manifest.json`, and returns the counts |

Another `config` name raises `ValueError`. A new export replaces the files.

`datasets.load_dataset("json", data_files="tvtropes_data/tropes.jsonl")` reads a file. The `dataset` extra installs `datasets`.

## Rows

| Config | Fields |
| :--- | :--- |
| `tropes` | `id`, `name`, `namespace`, `description`, `related` |
| `trope_examples` | `trope`, `work`, `work_title`, `media`, `text` |

A row has no `url`. Build the address from the identifier: `https://tvtropes.org/pmwiki/pmwiki.php/<id>`.

---
[← Read pages](client.md) · [Home](index.md) · [Next →](connection.md)
