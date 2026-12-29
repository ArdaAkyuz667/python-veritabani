-- Kara Kartal 1903 Maç Takvimi API - veritabanı şeması
CREATE TABLE IF NOT EXISTS mac (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    rakip     TEXT NOT NULL,
    turnuva   TEXT NOT NULL,
    saha      TEXT NOT NULL,
    tarih     TEXT NOT NULL,
    stadyum   TEXT,
    sonuc     TEXT,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
