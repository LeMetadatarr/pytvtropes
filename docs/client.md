# Read pages
<!-- agent-hint
covers: which pages pytvtropes reads and what each call returns
source: pytvtropes/trope.py, pytvtropes/work.py, pytvtropes/index.py, pytvtropes/models.py, pytvtropes/__main__.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

This page reads tropes, works and index pages. The examples use [synthetic pages](fixtures/README.md).

## Example

```python
import pytvtropes

print(pytvtropes.get_laconic("ExampleTrope"))
trope = pytvtropes.get_trope("Main/ExampleTrope")
print(trope.related)
work = pytvtropes.get_work("Film/ExampleMovie")
print(work.title, "|", work.media, "|", work.tropes)
print(pytvtropes.list_index("Tropes"))
```

```text
One invented sentence.
['Main/OtherExampleTrope']
Example Movie | Film | ['Main/ExampleTrope']
[('Main', 'ExampleTrope'), ('Main', 'OtherExampleTrope')]
```

## Page names

An identifier is `<Namespace>/<Page>`, with the page name as the site writes it in the address. `Main` holds tropes. A namespace such as `Film` or `Literature` holds works.

`get_trope` and `get_work` also take a full address. `get_work` needs a namespace, and it raises `ValueError` without one. There is no lookup by a title with spaces.

## Calls

| Call | Returns |
| :--- | :--- |
| `get_trope(page, namespace="Main")` | `Trope` |
| `get_work(page, namespace="")` | `Work` |
| `get_laconic(page)` | The one-sentence summary, or an empty string |
| `list_index(page="Tropes", namespace="Main")` | The `Main` links of an index page, as `(namespace, page)` |
| `iter_tropes(seeds=None)` | Those links for each seed page, each one time |
| `parse_trope(html, page)`, `parse_work(html, page, namespace)` | The same objects from HTML that you have |

`get_laconic` returns an empty string for each error, also for a refused request ([issue 11](https://github.com/LeMetadatarr/pytvtropes/issues/11)).

`iter_tropes` reads one level only. Its default seeds are in `pytvtropes.index.SEED_INDEXES`. A link on an index page can be a second index, not a trope.

## Fields

| Object | Fields |
| :--- | :--- |
| `Trope` | `id`, `name`, `namespace`, `page`, `url`, `description`, `related`, `examples`, `media_types`, and `works` |
| `Example` | `trope_id`, `work_id`, `work_title`, `media`, `text` |
| `Work` | `id`, `title`, `namespace`, `page`, `url`, `media`, `description`, `tropes` |

Each object has `as_dict`. `description` is the text of the paragraphs of the article, also of paragraphs that follow a list ([issue 13](https://github.com/LeMetadatarr/pytvtropes/issues/13)). `related` holds the `Main` links of these paragraphs. An example is one item of a list whose first wiki link is not a `Main` page. `media` is the folder label, or empty on a page with no folders. `Work.media` comes from the namespace. `Work.tropes` holds each `Main` link of the page.

pytvtropes reads one page for each call. It does not follow the sub-pages that a long page has, so the list of examples can be incomplete.

`pytvtropes.trope_to_extra(trope)` and `work_to_extra(work)` give flat dictionaries of strings with `tvtropes_` keys, such as `tvtropes_id` and `tvtropes_url`.

## Command line

```bash
pytvtropes trope ExampleTrope
pytvtropes work Film/ExampleMovie
pytvtropes index Tropes
pytvtropes export ExampleTrope --out tvtropes_data
```

The first three commands print JSON. `--delay SECONDS` goes before the command, and its default is 1.

---
[Home](index.md) · [Next →](dataset.md)
