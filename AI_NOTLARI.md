# AI KULLANIM NOTLARI

Şartname gereği: en az 5 prompt, TAM METİN, kabul/değişiklik gerekçesi. Aşağıyı kendi gerçek promptlarınla doldur.

## Prompt 1 — Plan ve Endpoint Tasarımı
- Tarih: 29.12.2026
- Araç: Gemini
- Amaç:BPR281 şartnamesine uygun Flask REST API mimarisini ve endpoint listesini planlamak.
- Prompt (tam metin):"BPR281 Python Programlama final projesi için Flask ve SQLite kullanarak kitap kaynağına yönelik bir
REST API tasarlamak istiyorum. GET /, GET /api/kitaplar (?q= arama destekli), GET /api/kitaplar/<id>, POST, PUT
ve DELETE endpoint'leri ile dosya yapısını (app.py, db.py, schema.sql, tests/) öner.
- Prompt 1 – Alınan Yanıtın Özeti: Uygulama (app.py), veritabanı (db.py, schema.sql) ve test (tests/) katmanlarını ayıran proje yapısı ile kitap kaynağına ait tüm CRUD ve ?q= arama endpoint'leri önerildi.
- Karar (kabul / red / değiştirme) ve gerekçe: Kabul edildi. Önerilen katmanlı dosya yapısı şartnameyle birebir örtüştüğü için doğrudan
uygulandı.

## Prompt 2 — Veritabanı Şeması ve Bağlantısı 
- Tarih: 29.12.2026
- Araç: Gemini
- Amaç:SQLite bağlantı yönetimini ve test veritabanı ayrımını kurmak.
- Prompt (tam metin):"Python sqlite3 modülü ile db.py dosyasını yaz. schema.sql dosyasını çalıştırarak kitap tablosunu
oluştursun. Gerçek veritabanı ile pytest test veritabanını Flask app.config['DATABASE'] üzerinden ayırabilmek
istiyorum."
- Prompt 2 – Alınan Yanıtın Özeti: app.config['DATABASE'] üzerinden canlı ve test veritabanlarını ayıran, schema.sql ile tabloyu kuran ve bağlantıları güvenli kapatan sqlite3 tabanlı db.py kodu üretildi.
- Karar (kabul / red / değiştirme) ve gerekçe:Kabul edildi. Bağlantıların with / close() ile güvenli kapatılması ve testlerde izole dosya
kullanılması sağlandı.

## Prompt 3 — Doğrulama ve hata yönetimi
- Tarih: 29.12.2026
- Araç: Gemini
- Amaç:Eksik alan, geçersiz yayın yılı ve bozuk JSON için 400/404 JSON hata dönüşlerini yazmak.
- Prompt (tam metin):"Flask POST ve PUT endpoint'leri için doğrulama fonksiyonu yaz. baslik zorunlu ve en fazla 200
karakter, yazar zorunlu, yayin
_yili isteğe bağlı ancak verilirse 1450 ile güncel yıl arasında tam sayı olmalı. Geçersiz
JSON gövdesinde ve tüm hatalarda {'hata': 'açıklama'} formatında JSON döndür."
- Prompt 3 – Alınan Yanıtın Özeti: baslik, yazar ve yayin_yili alanlarını denetleyen doğrulama fonksiyonu ile eksik veya geçersiz isteklerde 400 koduyla {"hata": "..."} JSON dönüşü sunuldu.
- Karar (kabul / red / değiştirme) ve gerekçe:Değiştirilerek kabul edildi. Boolean değerlerin Python'da int alt sınıfı olması nedeniyle
isinstance(yayin
_yili, bool) kontrolü eklendi.

## Prompt 4 — Testler
- Tarih: 29.12.2026
- Araç: Gemini
- Amaç:Şartnamedeki T1–T10 senaryolarının tamamını kapsayan pytest testlerini yazmak.
- Prompt (tam metin):"pytest kullanarak tests/test_
api.py dosyası oluştur. T1 (boş liste 200), T2 (geçerli POST 201), T3
(baslik eksik 400), T4 (olmayan id GET 404), T5 (PUT ve GET), T6 (DELETE 204 ve GET 404), T7 (?q=
büyük/küçük harf duyarsız arama), T8 (kalıcılık testi), T9 (bozuk JSON 400), T10 (GET / 200) testlerinin tamamını
içersin."
- Prompt 4 – Alınan Yanıtın Özeti: tmp_path ile izole test veritabanı oluşturan ve şartnamedeki T1–T10 senaryolarının tamamını kapsayan tests/test_api.py test kodu verildi.
- Karar (kabul / red / değiştirme) ve gerekçe:Kabul edildi. Testlerin her çalışmada tmp_path kullanarak temiz bir SQLite dosyasıyla
çalışması doğrulandı.

## Prompt 5 — Hata ayıklama
- Tarih: 29.12.2026
- Araç: Gemini
- Amaç:Bozuk JSON ve bulunamayan rotalarda Flask'ın HTML yerine JSON hata döndürmesini sağlamak.
- Prompt (tam metin):"Flask uygulamasında bozuk JSON gönderildiğinde veya var olmayan bir URL'ye istek atıldığında
varsayılan HTML hata sayfası yerine Content-Type: application/json ile {'hata': '...
'} yanıtı dönmesi için errorhandler
yapılandırmasını göster."
- Prompt 5 – Alınan Yanıtın Özeti: 400, 404, 405 ve 500 hatalarında Flask'ın varsayılan HTML sayfası yerine application/json formatında hata döndüren merkezi errorhandler yapısı paylaşıldı.
- Karar (kabul / red / değiştirme) ve gerekçe:Karar ve Gerekçe: Kabul edildi. 400, 404, 405 ve 500 için merkezi JSON hata yöneticileri eklendi.
