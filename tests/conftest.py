import pathlib

import pytest

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture
def chekhovs_gun_html() -> str:
    return (FIXTURES / "ChekhovsGun.html").read_text(encoding="utf-8")


@pytest.fixture
def inception_html() -> str:
    return (FIXTURES / "Film_Inception.html").read_text(encoding="utf-8")


@pytest.fixture
def laconic_chekhovs_gun_html() -> str:
    return (FIXTURES / "Laconic_ChekhovsGun.html").read_text(encoding="utf-8")


@pytest.fixture
def search_chekhov_gun_html() -> str:
    return (FIXTURES / "search_chekhov_gun.html").read_text(encoding="utf-8")
