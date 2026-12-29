"""SQLite bağlantısı ve şema işlemleri."""
import os
import sqlite3

SCHEMA_YOLU = os.path.join(os.path.dirname(__file__), "schema.sql")


def _tr_normalize(metin):
    """Türkçe harfleri büyük/küçük harf duyarsız karşılaştırmak için sadeleştirir."""
    if metin is None:
        return None
    return (
        str(metin)
        .replace("İ", "i")
        .replace("I", "i")
        .replace("ı", "i")
        .lower()
    )


def baglanti_ac(db_yolu):
    """Yeni bir SQLite bağlantısı açar (satırlar sözlük gibi okunur)."""
    baglanti = sqlite3.connect(db_yolu)
    baglanti.row_factory = sqlite3.Row
    baglanti.create_function("tr_normalize", 1, _tr_normalize)
    return baglanti


def sema_olustur(db_yolu):
    """schema.sql dosyasındaki tabloları (yoksa) oluşturur."""
    baglanti = baglanti_ac(db_yolu)
    try:
        with open(SCHEMA_YOLU, encoding="utf-8") as f:
            baglanti.executescript(f.read())
        baglanti.commit()
    finally:
        baglanti.close()
