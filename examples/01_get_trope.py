"""Fetch a single trope page into a Trope dataclass."""
import pytvtropes

pytvtropes.set_delay(1.0)
trope = pytvtropes.get_trope("ChekhovsGun")
print(trope.id, "|", trope.name)
print(trope.description[:200])
