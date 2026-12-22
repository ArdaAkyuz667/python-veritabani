"""Kara Kartal 1903 - Beşiktaş Maç Takvimi REST API (Flask + SQLite)."""
import os
import re
import sqlite3
from datetime import date

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException

import db

TURNUVALAR = ("Süper Lig", "UEFA Avrupa Ligi", "Türkiye Kupası")
SAHALAR = ("İç Saha", "Deplasman")
SONUCLAR = ("Galibiyet", "Beraberlik", "Mağlubiyet")
VARSAYILAN_DB = os.path.join(os.path.dirname(__file__), "besiktas.db")
ALANLAR = "id, rakip, turnuva, saha, tarih, stadyum, sonuc, olusturma"
TARIH_DESENI = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def hata(mesaj, kod):
    """Hatalar da JSON olarak döner: {"hata": "açıklama"}."""
    return jsonify({"hata": mesaj}), kod


def _tarih_gecerli_mi(deger):
    """YYYY-MM-DD biçiminde, gerçekten var olan ve 1903'ten sonraki bir tarih mi?"""
    if not isinstance(deger, str) or not TARIH_DESENI.match(deger):
        return False
    try:
        return date.fromisoformat(deger).year >= 1903
    except ValueError:
        return False


def dogrula(veri):
    """Gövdeyi doğrular. Hata varsa mesaj, yoksa None döner."""
    if not isinstance(veri, dict):
        return "Gövde bir JSON nesnesi olmalı."

    rakip = veri.get("rakip")
    if not isinstance(rakip, str) or not rakip.strip():
        return "rakip zorunludur ve boş olmayan bir metin olmalıdır."
    if len(rakip) > 200:
        return "rakip en fazla 200 karakter olabilir."

    if veri.get("turnuva") not in TURNUVALAR:
        return "turnuva zorunludur ve şunlardan biri olmalıdır: " + ", ".join(TURNUVALAR)

    if veri.get("saha") not in SAHALAR:
        return "saha zorunludur ve şunlardan biri olmalıdır: " + ", ".join(SAHALAR)

    if not _tarih_gecerli_mi(veri.get("tarih")):
        return "tarih zorunludur ve YYYY-AA-GG biçiminde geçerli bir tarih olmalıdır."

    stadyum = veri.get("stadyum")
    if stadyum is not None and (not isinstance(stadyum, str) or len(stadyum) > 200):
        return "stadyum en fazla 200 karakterlik bir metin olmalıdır."

    sonuc = veri.get("sonuc")
    if sonuc is not None and sonuc not in SONUCLAR:
        return "sonuc şunlardan biri olmalıdır: " + ", ".join(SONUCLAR)
    return None


def satir_to_dict(satir):
    return dict(satir)


def create_app(db_yolu=None):
    """Uygulama fabrikası; testler ayrı bir db_yolu verir."""
    app = Flask(__name__)
    app.config["JSON_AS_ASCII"] = False
    app.json.ensure_ascii = False
    app.config["DB_YOLU"] = db_yolu or VARSAYILAN_DB
    db.sema_olustur(app.config["DB_YOLU"])

    def get_db():
        if "db" not in g:
            g.db = db.baglanti_ac(app.config["DB_YOLU"])
        return g.db

    @app.teardown_appcontext
    def baglantiyi_kapat(_hata):
        baglanti = g.pop("db", None)
        if baglanti is not None:
            baglanti.close()

    def mac_getir(mac_id):
        return get_db().execute(
            f"SELECT {ALANLAR} FROM mac WHERE id = ?", (mac_id,)
        ).fetchone()

    # ---------- Rotalar ----------
    @app.get("/")
    def ana_ekran():
        return jsonify(
            {
                "api": "Kara Kartal 1903 Maç Takvimi API",
                "aciklama": "Beşiktaş maç takvimine HTTP üzerinden erişim sağlar.",
                "endpointler": [
                    {"yontem": "GET", "yol": "/", "aciklama": "API tanıtımı"},
                    {"yontem": "GET", "yol": "/api/maclar", "aciklama": "Tüm maçlar (?q= rakip/stadyum araması, ?turnuva=, ?saha=)"},
                    {"yontem": "GET", "yol": "/api/maclar/{id}", "aciklama": "Tek maç"},
                    {"yontem": "POST", "yol": "/api/maclar", "aciklama": "Yeni maç"},
                    {"yontem": "PUT", "yol": "/api/maclar/{id}", "aciklama": "Maç güncelle"},
                    {"yontem": "DELETE", "yol": "/api/maclar/{id}", "aciklama": "Maç sil"},
                ],
            }
        )

    @app.get("/api/maclar")
    def mac_listele():
        kosullar, parametreler = [], []

        q = (request.args.get("q") or "").strip()
        if q:
            kacisli = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            kosullar.append(
                "(tr_normalize(rakip) LIKE '%' || tr_normalize(?) || '%' ESCAPE '\\' "
                "OR tr_normalize(COALESCE(stadyum, '')) LIKE '%' || tr_normalize(?) || '%' ESCAPE '\\')"
            )
            parametreler += [kacisli, kacisli]

        for alan in ("turnuva", "saha"):
            deger = (request.args.get(alan) or "").strip()
            if deger:
                kosullar.append(f"{alan} = ?")
                parametreler.append(deger)

        sorgu = f"SELECT {ALANLAR} FROM mac"
        if kosullar:
            sorgu += " WHERE " + " AND ".join(kosullar)
        sorgu += " ORDER BY tarih, id"
        satirlar = get_db().execute(sorgu, parametreler).fetchall()
        return jsonify([satir_to_dict(s) for s in satirlar]), 200

    @app.get("/api/maclar/<int:mac_id>")
    def mac_tek(mac_id):
        satir = mac_getir(mac_id)
        if satir is None:
            return hata("Maç bulunamadı.", 404)
        return jsonify(satir_to_dict(satir)), 200

    @app.post("/api/maclar")
    def mac_ekle():
        veri = request.get_json(silent=True)  # bozuk JSON -> None
        if veri is None:
            return hata("Geçersiz veya eksik JSON gövdesi.", 400)
        mesaj = dogrula(veri)
        if mesaj:
            return hata(mesaj, 400)

        baglanti = get_db()
        imlec = baglanti.execute(
            "INSERT INTO mac (rakip, turnuva, saha, tarih, stadyum, sonuc) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (veri["rakip"].strip(), veri["turnuva"], veri["saha"], veri["tarih"],
             veri.get("stadyum"), veri.get("sonuc")),
        )
        baglanti.commit()
        return jsonify(satir_to_dict(mac_getir(imlec.lastrowid))), 201

    @app.put("/api/maclar/<int:mac_id>")
    def mac_guncelle(mac_id):
        veri = request.get_json(silent=True)
        if veri is None:
            return hata("Geçersiz veya eksik JSON gövdesi.", 400)
        if mac_getir(mac_id) is None:
            return hata("Maç bulunamadı.", 404)
        mesaj = dogrula(veri)
        if mesaj:
            return hata(mesaj, 400)

        baglanti = get_db()
        baglanti.execute(
            "UPDATE mac SET rakip = ?, turnuva = ?, saha = ?, tarih = ?, "
            "stadyum = ?, sonuc = ? WHERE id = ?",
            (veri["rakip"].strip(), veri["turnuva"], veri["saha"], veri["tarih"],
             veri.get("stadyum"), veri.get("sonuc"), mac_id),
        )
        baglanti.commit()
        return jsonify(satir_to_dict(mac_getir(mac_id))), 200

    @app.delete("/api/maclar/<int:mac_id>")
    def mac_sil(mac_id):
        baglanti = get_db()
        imlec = baglanti.execute("DELETE FROM mac WHERE id = ?", (mac_id,))
        baglanti.commit()
        if imlec.rowcount == 0:
            return hata("Maç bulunamadı.", 404)
        return "", 204

    # ---------- Hata yönetimi (hepsi JSON) ----------
    @app.errorhandler(HTTPException)
    def http_hatasi(e):
        mesajlar = {404: "Kaynak bulunamadı.", 405: "Bu yol için yöntem desteklenmiyor."}
        return hata(mesajlar.get(e.code, e.description), e.code)

    @app.errorhandler(sqlite3.Error)
    def veritabani_hatasi(_e):
        return hata("Veritabanı hatası oluştu.", 500)

    @app.errorhandler(Exception)
    def beklenmeyen_hata(_e):
        return hata("Beklenmeyen bir sunucu hatası oluştu.", 500)

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
