# Test Notları (`tests/test_api.py`)

Testler `python -m pytest -v` komutuyla, gerçek `saatler.db` veritabanından ayrı geçici bir SQLite test veritabanı (`tmp_path`) üzerinde çalıştırılmıştır.

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Durum |
| :--- | :--- | :--- | :--- | :--- |
| T1 | Veri yokken `GET /api/saatler` | 200 ve boş dizi `[]` | 200 ve `[]` döndü | Geçti |
| T2 | Geçerli saat (`PRX Powermatic 80`, `Tissot`, `2021`) ile `POST /api/saatler` | 201; yanıtta `id` ve kayıt bilgisi | 201; `id` ve tüm alanlar döndü | Geçti |
| T3 | `POST`'ta zorunlu `model` alanını çıkarın | 400 ve JSON hata mesajı | 400 ve `{"hata": "..."}` döndü | Geçti |
| T4 | `GET /api/saatler/9999` | 404 | 404 ve `{"hata": "..."}` döndü | Geçti |
| T5 | `PUT` ile `marka` alanını değiştirin, ardından `GET` yapın | 200; değişiklik `GET` yanıtında görünür | 200; `marka` güncellendi, `model` korundu | Geçti |
| T6 | `DELETE` yapın, sonra aynı `id` ile `GET` gönderin | `DELETE` 204; sonraki `GET` 404 | `DELETE` 204, sonraki `GET` 404 döndü | Geçti |
| T7 | `?q=pRx` ile karışık büyük/küçük harfle model araması | Yalnızca eşleşen kayıtlar döner | 200; yalnızca `PRX Powermatic` döndü | Geçti |
| T8 | Sunucu/istemci yeniden başlatıldıktan sonra `GET` | Önceki kayıtlar korunur | 200; önceki kayıt veritabanında korundu | Geçti |
| T9 | Bozuk JSON gövdesiyle `POST` isteği | 400 | 400 ve `{"hata": "..."}` döndü | Geçti |
| T10 | `GET /` | 200; API adı ve endpoint listesi | 200; `api` ve `endpoints` listesi döndü | Geçti |

## pytest Özeti
- Toplam test sayısı: **10**
- Geçen: **10**
- Kalan: **0**