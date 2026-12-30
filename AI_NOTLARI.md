# Yapay Zekâ Kullanım Kaydı (AI_NOTLARI.md)

Proje geliştirme sürecinde planlama, veritabanı tasarımı, doğrulama, test ve hata ayıklama aşamalarında yapay zekâ desteğinden yararlanılmış ve alınan her çıktı incelenerek gerekirse değiştirilmiştir.

---

## Prompt 1 – Plan ve Endpoint Tasarımı
- *Araç:* Gemini
- *Tarih:* 29.12.2026
- *Amaç:* BPR281 şartnamesine uygun Flask REST API mimarisini ve endpoint listesini planlamak.
- *Tam Metin:* "BPR281 Python Programlama final projesi için Flask ve SQLite kullanarak maç takvimi kaynağına yönelik bir REST API tasarlamak istiyorum. GET /, GET /api/maclar (?q= arama, ?turnuva= ve ?saha= filtreleme destekli), GET /api/maclar/<id>, POST, PUT ve DELETE endpoint'leri ile dosya yapısını (app.py, db.py, schema.sql, tests/) öner."
- *Yanıt Özeti:* Katmanlı dosya yapısı ve CRUD endpoint listesi önerildi.
- *Karar ve Gerekçe:* Kabul edildi. Önerilen katmanlı dosya yapısı şartnameyle birebir örtüştüğü için doğrudan uygulandı.

## Prompt 2 – Veritabanı Şeması ve Bağlantısı
- *Araç:* Gemini
- *Tarih:* 29.12.2026
- *Amaç:* SQLite bağlantı yönetimini ve test veritabanı ayrımını kurmak.
- *Tam Metin:* "Python sqlite3 modülü ile db.py dosyasını yaz. schema.sql dosyasını çalıştırarak mac tablosunu oluştursun. Gerçek veritabanı ile pytest test veritabanını Flask app.config['DATABASE'] üzerinden ayırabilmek istiyorum."
- *Yanıt Özeti:* SQLite bağlantı yönetimi, şema başlatma ve test veritabanı ayrımı önerildi.
- *Karar ve Gerekçe:* Kabul edildi. Bağlantıların with / close() ile güvenli kapatılması ve testlerde izole dosya kullanılması sağlandı.

## Prompt 3 – Doğrulama ve Hata Yönetimi
- *Araç:* Gemini
- *Tarih:* 29.12.2026
- *Amaç:* Eksik alan, geçersiz tarih/turnuva/saha ve bozuk JSON için 400/404 JSON hata dönüşlerini yazmak.
- *Tam Metin:* "Flask POST ve PUT endpoint'leri için doğrulama fonksiyonu yaz. rakip, turnuva, saha ve tarih zorunlu olsun; tarih YYYY-AA-GG biçiminde geçerli bir tarih ve yılı en az 1903 olmalı, stadyum ve sonuc isteğe bağlı olsun. Geçersiz JSON gövdesinde ve tüm hatalarda {'hata': 'açıklama'} formatında JSON döndür."
- *Yanıt Özeti:* POST ve PUT için doğrulama fonksiyonu ve JSON hata dönüşleri önerildi.
- *Karar ve Gerekçe:* Değiştirilerek kabul edildi. Tarih doğrulaması için date.fromisoformat() ile geçersiz takvim günlerinin (ör. 30 Şubat) elenmesi ve yıl >= 1903 kontrolü (_tarih_gecerli_mi) eklendi.

## Prompt 4 – Otomatik Testler (pytest)
- *Araç:* Gemini
- *Tarih:* 29.12.2026
- *Amaç:* Şartnamedeki T1–T10 senaryolarının tamamını kapsayan pytest testlerini yazmak.
- *Tam Metin:* "pytest kullanarak tests/test_api.py dosyası oluştur. T1 (boş liste 200), T2 (geçerli maç POST 201), T3 (rakip eksik 400), T4 (olmayan id GET 404), T5 (PUT ve GET), T6 (DELETE 204 ve GET 404), T7 (?q= büyük/küçük harf duyarsız arama), T8 (kalıcılık testi), T9 (bozuk JSON 400), T10 (GET / 200) testlerinin tamamını içersin."
- *Yanıt Özeti:* T1–T10 senaryolarını kapsayan, izole veritabanı kullanan pytest testleri önerildi.
- *Karar ve Gerekçe:* Kabul edildi. Testlerin her çalışmada tmp_path kullanarak temiz bir SQLite dosyasıyla çalışması doğrulandı.

## Prompt 5 – Hata Ayıklama ve JSON Content-Type
- *Araç:* Gemini
- *Tarih:* 29.12.2026
- *Amaç:* Bozuk JSON ve bulunamayan rotalarda Flask'ın HTML yerine JSON hata döndürmesini sağlamak.
- *Tam Metin:* "Flask uygulamasında bozuk JSON gönderildiğinde veya var olmayan bir URL'ye istek atıldığında varsayılan HTML hata sayfası yerine Content-Type: application/json ile {'hata': '...'} yanıtı dönmesi için errorhandler yapılandırmasını göster."
- *Yanıt Özeti:* errorhandler ile hataların JSON olarak döndürülmesi önerildi.
- *Karar ve Gerekçe:* Kabul edildi. 400, 404, 405 ve 500 için merkezi JSON hata yöneticileri eklendi.

---

## Kod Açıklamaları (Kendi Sözlerimle)

### 1. Route Fonksiyonu – mac_ekle() (app.py)
python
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

Bu fonksiyon POST /api/maclar isteğini karşılar. Gövde okunamazsa veya dogrula() bir hata mesajı döndürürse 400 koduyla JSON hata verilir. Veri geçerliyse SQL injection riskine karşı parametreli sorgu (?) ile mac tablosuna kayıt eklenir ve eklenen maç 201 Created koduyla geri döndürülür.

### 2. Doğrulama Koşulu – _tarih_gecerli_mi() (app.py)
python
def _tarih_gecerli_mi(deger):
    if not isinstance(deger, str) or not TARIH_DESENI.match(deger):
        return False
    try:
        return date.fromisoformat(deger).year >= 1903
    except ValueError:
        return False

Bu fonksiyon tarihin metin olup olmadığını ve YYYY-AA-GG biçimine uyduğunu kontrol eder. date.fromisoformat() ile 30 Şubat gibi var olmayan tarihler elenir. Yılı 1903'ten küçük tarihler de kabul edilmez. dogrula() bu kontrol başarısız olursa hata mesajı döndürür.