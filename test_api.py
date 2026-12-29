from app import create_app
from conftest import GECERLI_MAC


def _ekle(client, **degisiklik):
    veri = {**GECERLI_MAC, **degisiklik}
    return client.post("/api/maclar", json=veri)


def test_t1_veri_yokken_liste_bos(client):
    r = client.get("/api/maclar")
    assert r.status_code == 200
    assert r.get_json() == []


def test_t2_gecerli_mac_ekle(client):
    r = _ekle(client)
    assert r.status_code == 201
    govde = r.get_json()
    assert govde["id"] == 1
    assert govde["rakip"] == "Galatasaray"
    assert govde["olusturma"]


def test_t3_rakip_eksik_400(client):
    veri = {k: v for k, v in GECERLI_MAC.items() if k != "rakip"}
    r = client.post("/api/maclar", json=veri)
    assert r.status_code == 400
    assert "hata" in r.get_json()


def test_t4_olmayan_id_404(client):
    r = client.get("/api/maclar/9999")
    assert r.status_code == 404
    assert "hata" in r.get_json()


def test_t5_put_sonra_get(client):
    mac_id = _ekle(client).get_json()["id"]
    yeni = {**GECERLI_MAC, "sonuc": "Beraberlik"}
    r = client.put(f"/api/maclar/{mac_id}", json=yeni)
    assert r.status_code == 200
    r = client.get(f"/api/maclar/{mac_id}")
    assert r.get_json()["sonuc"] == "Beraberlik"


def test_t6_delete_sonra_get_404(client):
    mac_id = _ekle(client).get_json()["id"]
    assert client.delete(f"/api/maclar/{mac_id}").status_code == 204
    assert client.get(f"/api/maclar/{mac_id}").status_code == 404


def test_t7_arama_buyuk_kucuk_harf_duyarsiz(client):
    _ekle(client, rakip="Galatasaray")
    _ekle(client, rakip="Çaykur Rizespor", stadyum="Çaykur Didi Stadyumu")
    for sorgu in ("galata", "GALATASARAY", "gALAta"):
        sonuc = client.get("/api/maclar", query_string={"q": sorgu}).get_json()
        assert [m["rakip"] for m in sonuc] == ["Galatasaray"]
    # Türkçe harfler ve stadyum adıyla arama
    assert len(client.get("/api/maclar", query_string={"q": "ÇAYKUR"}).get_json()) == 1
    assert len(client.get("/api/maclar", query_string={"q": "didi"}).get_json()) == 1
    # q boşsa tüm kayıtlar döner
    assert len(client.get("/api/maclar?q=").get_json()) == 2


def test_t8_yeniden_baslatinca_veri_korunur(db_yolu):
    ilk = create_app(db_yolu).test_client()
    ilk.post("/api/maclar", json=GECERLI_MAC)
    # "Sunucu yeniden başlatıldı": aynı dosyayla yeni uygulama
    ikinci = create_app(db_yolu).test_client()
    sonuc = ikinci.get("/api/maclar").get_json()
    assert len(sonuc) == 1 and sonuc[0]["rakip"] == "Galatasaray"


def test_t9_bozuk_json_400(client):
    r = client.post("/api/maclar", data="{bozuk json", content_type="application/json")
    assert r.status_code == 400
    assert "hata" in r.get_json()


def test_t10_ana_ekran(client):
    r = client.get("/")
    assert r.status_code == 200
    govde = r.get_json()
    assert govde["api"]
    assert len(govde["endpointler"]) >= 6


# ---- Ek doğrulama ve filtre testleri ----
def test_gecersiz_tarih_400(client):
    assert _ekle(client, tarih="30-11-2026").status_code == 400
    assert _ekle(client, tarih="2026-02-30").status_code == 400
    assert _ekle(client, tarih=20261130).status_code == 400


def test_gecersiz_turnuva_saha_sonuc_400(client):
    assert _ekle(client, turnuva="Hazırlık Maçı").status_code == 400
    assert _ekle(client, saha="Tarafsız").status_code == 400
    assert _ekle(client, sonuc="Kazandı").status_code == 400
    assert _ekle(client, rakip="A" * 201).status_code == 400


def test_turnuva_ve_saha_filtresi(client):
    _ekle(client, rakip="Celtic FC", turnuva="UEFA Avrupa Ligi", saha="Deplasman")
    _ekle(client)
    avrupa = client.get("/api/maclar?turnuva=UEFA Avrupa Ligi").get_json()
    assert [m["rakip"] for m in avrupa] == ["Celtic FC"]
    ic_saha = client.get("/api/maclar", query_string={"saha": "İç Saha"}).get_json()
    assert [m["rakip"] for m in ic_saha] == ["Galatasaray"]


def test_liste_tarihe_gore_siralanir(client):
    _ekle(client, rakip="Sonraki", tarih="2027-01-17")
    _ekle(client, rakip="Önceki", tarih="2026-11-05")
    assert [m["rakip"] for m in client.get("/api/maclar").get_json()] == ["Önceki", "Sonraki"]


def test_olmayan_id_put_delete_404(client):
    assert client.put("/api/maclar/5", json=GECERLI_MAC).status_code == 404
    assert client.delete("/api/maclar/5").status_code == 404


def test_bilinmeyen_yol_json_404(client):
    r = client.get("/yok")
    assert r.status_code == 404
    assert "hata" in r.get_json()
