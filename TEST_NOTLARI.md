# TEST NOTLARI

`pytest -v` çıktısını çalıştırdıktan sonra "Gerçekleşen" ve "Karar" sütunlarını kendi sonucunla doldur.

| No | Test girdisi | Beklenen sonuç | Gerçekleşen | Karar |
|---|---|---|---|---|
| T1 | Veri yokken GET /api/oyuncular | 200 ve boş dizi | | |
| T2 | Geçerli oyuncu ile POST /api/oyuncular | 201; yanıtta id ve kayıt bilgisi | | |
| T3 | POST'ta ad_soyad alanını çıkar | 400 ve JSON hata mesajı | | |
| T4 | GET /api/oyuncular/9999 | 404 | | |
| T5 | PUT ile pozisyonu değiştir, sonra GET | 200; değişiklik GET'te görünür | | |
| T6 | DELETE yap, sonra aynı id ile GET | DELETE 204; GET 404 | | |
| T7 | ?q= ile adın bir parçası (harf karışık) | Yalnızca eşleşen kayıtlar | | |
| T8 | Sunucuyu durdurup yeniden başlat, GET | Önceki kayıtlar korunur | | |
| T9 | Bozuk JSON ile POST | 400 | | |
| T10 | GET / | 200; API adı ve endpoint listesi | | |

Pytest çıktı özeti: (buraya yapıştır)
