"""HF-publishable dataset export for the TVTropes knowledge graph.

Two streaming configs mirror the graph's two entity tables:

``tropes``
    One row per trope: ``id, name, namespace, description, related[]``.
``trope_examples``
    One row per cross-reference edge: ``trope, work, work_title, media, text``.

Rows are written as JSON Lines (one object per line), which loads directly with
``datasets.load_dataset("json", ...)`` and streams without holding the corpus in
memory.  :func:`export_jsonl` writes a single config from an iterable of
:class:`~pytvtropes.models.Trope`; :func:`export_all` writes both configs and an
optional ``dataset_infos``-style manifest.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List

from pytvtropes.models import Trope

CONFIGS = ("tropes", "trope_examples")


def trope_row(trope: Trope) -> dict:
    """Row for the ``tropes`` config."""
    return {
        "id": trope.id,
        "name": trope.name,
        "namespace": trope.namespace,
        "description": trope.description,
        "related": list(trope.related),
    }


def example_rows(trope: Trope) -> List[dict]:
    """Rows for the ``trope_examples`` config (one per edge)."""
    rows: List[dict] = []
    for ex in trope.examples:
        rows.append(
            {
                "trope": ex.trope_id,
                "work": ex.work_id,
                "work_title": ex.work_title,
                "media": ex.media,
                "text": ex.text,
            }
        )
    return rows


def export_jsonl(tropes: Iterable[Trope], path: str, config: str = "tropes") -> int:
    """Write one config to a JSONL file. Returns the number of rows written.

    Args:
        tropes: Iterable of populated :class:`Trope` objects.
        path:   Output ``.jsonl`` path.
        config: ``"tropes"`` or ``"trope_examples"``.
    """
    if config not in CONFIGS:
        raise ValueError(f"unknown config {config!r}; expected one of {CONFIGS}")
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(out, "w", encoding="utf-8") as fh:
        for trope in tropes:
            if config == "tropes":
                fh.write(json.dumps(trope_row(trope), ensure_ascii=False) + "\n")
                n += 1
            else:
                for row in example_rows(trope):
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    n += 1
    return n


def export_all(tropes: Iterable[Trope], out_dir: str) -> Dict[str, int]:
    """Write both configs under ``out_dir`` as ``<config>.jsonl``.

    The input is materialised once (configs are derived from the same objects),
    so pass a list for large corpora rather than a single-use generator.

    Returns a ``{config: row_count}`` summary.
    """
    tropes = list(tropes)
    counts: Dict[str, int] = {}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for config in CONFIGS:
        counts[config] = export_jsonl(tropes, str(out / f"{config}.jsonl"), config)
    (out / "manifest.json").write_text(
        json.dumps({"configs": counts}, indent=2), encoding="utf-8"
    )
    return counts
