"""Kara Kartal 1903 sitesindeki 2026-2027 fikstürünü (13 maç) veritabanına yükler.
Tablo doluysa hiçbir şey eklemez, böylece iki kez çalıştırmak güvenlidir."""
import db
from app import VARSAYILAN_DB

MACLAR = [
    ("Celtic FC", "UEFA Avrupa Ligi", "Deplasman", "2026-11-05", "Celtic Park, Glasgow (İskoçya)", "Mağlubiyet"),
    ("Gençlerbirliği", "Süper Lig", "İç Saha", "2026-11-08", "Tüpraş Stadyumu, İstanbul", "Galibiyet"),
    ("Konyaspor", "Süper Lig", "Deplasman", "2026-11-22", "Konya Büyükşehir Belediye Stadyumu", "Galibiyet"),
    ("Hapoel Be'er Şeva", "UEFA Avrupa Ligi", "İç Saha", "2026-11-26", "Tüpraş Stadyumu, İstanbul", "Galibiyet"),
    ("Galatasaray", "Süper Lig", "İç Saha", "2026-11-30", "Tüpraş Stadyumu, İstanbul", "Beraberlik"),
    ("Samsunspor", "Süper Lig", "İç Saha", "2026-12-06", "Tüpraş Stadyumu, İstanbul", "Galibiyet"),
    ("Bayer 04 Leverkusen", "UEFA Avrupa Ligi", "Deplasman", "2026-12-10", "BayArena, Leverkusen (Almanya)", "Mağlubiyet"),
    ("Gaziantep FK", "Süper Lig", "Deplasman", "2026-12-14", "Gaziantep Büyükşehir Stadyumu", "Galibiyet"),
    ("Çaykur Rizespor", "Süper Lig", "İç Saha", "2026-12-20", "Tüpraş Stadyumu, İstanbul", None),
    ("Eskişehirspor", "Türkiye Kupası", "İç Saha", "2026-12-24", "Tüpraş Stadyumu, İstanbul", None),
    ("Göztepe", "Süper Lig", "Deplasman", "2027-01-17", "Gürsel Aksel Stadyumu, İzmir", None),
    ("Union Saint-Gilloise", "UEFA Avrupa Ligi", "İç Saha", "2027-01-21", "Tüpraş Stadyumu, İstanbul", None),
    ("Omonia", "UEFA Avrupa Ligi", "Deplasman", "2027-01-28", "Lefkoşa (Kıbrıs)", None),
]


def yukle(db_yolu=VARSAYILAN_DB):
    db.sema_olustur(db_yolu)
    baglanti = db.baglanti_ac(db_yolu)
    try:
        if baglanti.execute("SELECT COUNT(*) FROM mac").fetchone()[0] > 0:
            print("Tablo dolu, ekleme yapılmadı.")
            return
        baglanti.executemany(
            "INSERT INTO mac (rakip, turnuva, saha, tarih, stadyum, sonuc) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            MACLAR,
        )
        baglanti.commit()
        print(f"{len(MACLAR)} maç yüklendi.")
    finally:
        baglanti.close()


if __name__ == "__main__":
    yukle()
