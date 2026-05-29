"""Serialise a trope into an ExternalIds.extra dict anchored on tvtropes_id."""
import json

import pytvtropes
from pytvtropes.ids import trope_to_extra

trope = pytvtropes.get_trope("ChekhovsGun")
extra = trope_to_extra(trope)
print(json.dumps(extra, ensure_ascii=False, indent=2))
