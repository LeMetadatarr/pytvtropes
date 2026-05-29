"""Enumerate tropes / sub-indexes linked from an index page."""
import pytvtropes

for namespace, page in pytvtropes.list_index("Tropes")[:25]:
    print(f"{namespace}/{page}")
