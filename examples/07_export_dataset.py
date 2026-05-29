"""Export a few tropes into the tropes + trope_examples JSONL configs."""
import pytvtropes

pages = ["ChekhovsGun", "BrickJoke", "RedHerring"]
tropes = [pytvtropes.get_trope(p) for p in pages]
counts = pytvtropes.export_all(tropes, "./tvtropes_data")
print("rows per config:", counts)
