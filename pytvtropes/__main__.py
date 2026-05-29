"""Command-line entry point for pytvtropes.

Examples:
    python -m pytvtropes trope ChekhovsGun
    python -m pytvtropes work Film/Inception
    python -m pytvtropes index Tropes
    python -m pytvtropes export ChekhovsGun BrickJoke --out ./tvtropes_data
"""
from __future__ import annotations

import argparse
import json
import sys

from pytvtropes import dataset, get_trope, get_work, list_index
from pytvtropes.transport import set_delay


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pytvtropes")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_t = sub.add_parser("trope", help="fetch a trope page")
    p_t.add_argument("page", help="WikiWord or Namespace/Page or URL")

    p_w = sub.add_parser("work", help="fetch a work page")
    p_w.add_argument("page", help="Namespace/Page or URL")

    p_i = sub.add_parser("index", help="list tropes linked from an index page")
    p_i.add_argument("page", nargs="?", default="Tropes")

    p_e = sub.add_parser("export", help="export tropes to JSONL configs")
    p_e.add_argument("pages", nargs="+", help="trope pages to export")
    p_e.add_argument("--out", default="./tvtropes_data")

    args = parser.parse_args(argv)
    set_delay(args.delay)

    if args.cmd == "trope":
        _print(get_trope(args.page).as_dict)
    elif args.cmd == "work":
        _print(get_work(args.page).as_dict)
    elif args.cmd == "index":
        _print([f"{ns}/{pg}" for ns, pg in list_index(args.page)])
    elif args.cmd == "export":
        tropes = [get_trope(p) for p in args.pages]
        counts = dataset.export_all(tropes, args.out)
        _print(counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
