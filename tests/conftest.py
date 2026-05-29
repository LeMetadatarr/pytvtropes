import pathlib

import pytest

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture
def chekhovs_gun_html() -> str:
    return (FIXTURES / "ChekhovsGun.html").read_text(encoding="utf-8")
