"""Live smoke test — hits tvtropes.org. Run with ``pytest -m live``."""
import pytest

import pytvtropes


@pytest.mark.live
def test_live_get_trope():
    pytvtropes.set_delay(1.0)
    t = pytvtropes.get_trope("ChekhovsGun")
    assert t.id == "Main/ChekhovsGun"
    assert t.description
    assert t.examples
    extra = pytvtropes.trope_to_extra(t)
    assert extra["tvtropes_id"] == "Main/ChekhovsGun"
