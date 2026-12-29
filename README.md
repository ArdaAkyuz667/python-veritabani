# Beşiktaş Oyuncu API

Beşiktaş taraftarlarının ve fan uygulaması geliştiricilerinin kadro bilgisine HTTP üzerinden ulaşmasını sağlayan REST API. Flask + SQLite ile geliştirilmiştir. (BPR281 Final Projesi)

## Kurulum
```
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma
```
python app.py
```
Sunucu `http://127.0.0.1:5000` adresinde açılır. İlk çalıştırmada `besiktas.db` otomatik oluşur.

## Test
```
pytest -v
```
Testler her seferinde geçici bir test veritabanı kullanır; gerçek veriye dokunmaz.

## Endpoint tablosu
| Yöntem | Yol | Açıklama | Başarı | Hata |
|---|---|---|---|---|
| GET | / | API tanıtımı ve endpoint listesi | 200 | — |
| GET | /api/oyuncular | Tüm oyuncular, `?q=` ile ad araması | 200 | — |
| GET | /api/oyuncular/<id> | Tek oyuncu | 200 | 404 |
| POST | /api/oyuncular | Yeni oyuncu | 201 | 400 |
| PUT | /api/oyuncular/<id> | Oyuncu güncelle | 200 | 400, 404 |
| DELETE | /api/oyuncular/<id> | Oyuncu sil | 204 | 404 |

Alanlar: `ad_soyad` (zorunlu, ≤200), `pozisyon` (zorunlu: Kaleci, Defans, Orta saha, Forvet), `forma_no` (1–99, isteğe bağlı), `dogum_yili` (1960–bu yıl, isteğe bağlı).

Örnek istek:
```
curl -X POST http://127.0.0.1:5000/api/oyuncular -H "Content-Type: application/json" -d "{\"ad_soyad\":\"Orkun Kökçü\",\"pozisyon\":\"Orta saha\",\"forma_no\":10}"
```

## GitHub
<https://github.com/ArdaAkyuz667/python-veritabani>
