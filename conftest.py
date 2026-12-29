import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app  # noqa: E402


@pytest.fixture
def db_yolu(tmp_path):
    """Her test için gerçek veriden ayrı, geçici bir veritabanı dosyası."""
    return str(tmp_path / "test.db")


@pytest.fixture
def client(db_yolu):
    return create_app(db_yolu).test_client()


GECERLI_MAC = {
    "rakip": "Galatasaray",
    "turnuva": "Süper Lig",
    "saha": "İç Saha",
    "tarih": "2026-11-30",
    "stadyum": "Tüpraş Stadyumu, İstanbul",
}
