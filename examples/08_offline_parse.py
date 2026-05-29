"""Parse already-downloaded HTML offline (no network)."""
import pathlib

from pytvtropes import parse_trope

html = pathlib.Path("../tests/fixtures/ChekhovsGun.html").read_text(encoding="utf-8")
trope = parse_trope(html, "ChekhovsGun")
print(trope.name, "->", len(trope.examples), "examples,", len(trope.related), "related")
