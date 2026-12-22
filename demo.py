"""Ekran görüntüleri için demo: 201, 400 ve 404 yanıtlarını gösterir.
Geçici bir veritabanı kullanır, gerçek veriye dokunmaz."""
import json
import os
import tempfile

from app import create_app

istemci = create_app(os.path.join(tempfile.mkdtemp(), "demo.db")).test_client()


def goster(baslik, cevap):
    print("=" * 50)
    print(baslik)
    print("Durum kodu:", cevap.status_code)
    if cevap.data:
        print(json.dumps(cevap.get_json(), indent=2, ensure_ascii=False))


goster("1) POST /api/maclar (gecerli mac)", istemci.post(
    "/api/maclar",
    json={"rakip": "Galatasaray", "turnuva": "Süper Lig", "saha": "İç Saha",
          "tarih": "2026-11-30", "stadyum": "Tüpraş Stadyumu, İstanbul"},
))
goster("2) POST /api/maclar (rakip eksik -> 400)", istemci.post(
    "/api/maclar", json={"turnuva": "Süper Lig", "saha": "İç Saha", "tarih": "2026-11-30"},
))
goster("3) GET /api/maclar/9999 (olmayan id -> 404)",
       istemci.get("/api/maclar/9999"))
