# Saat Koleksiyonu REST API (`saat-api`)

BPR281 Python Programlama dersi final projesi kapsamında geliştirilmiş, kişisel kol saati koleksiyonunu marka, model ve çıkış yılına göre yönetmeyi sağlayan SQLite tabanlı REST API.

## Proje Amacı ve Hedef Kullanıcı
Kendi kol saati koleksiyonunu dijital ortamda düzenli tutmak, yeni saat eklemek, güncellemek, silmek ve model adına göre arama yapmak isteyen kullanıcılar için JSON tabanlı bir REST API sağlar.

## Kullanılan Teknolojiler
- Python 3.11+
- Flask
- SQLite (`sqlite3`)
- pytest

## Kurulum
```bash
pip install -r requirements.txt
```

## Çalıştırma
```bash
python app.py
```
API varsayılan olarak `[http://127.0.0.1:5000](http://127.0.0.1:5000)` adresinde çalışır.

## Testleri Çalıştırma
Testler, gerçek `saatler.db` dosyasından ayrı geçici bir SQLite test veritabanı (`tmp_path`) üzerinde çalışır:
```bash
python -m pytest -v
```

## Endpoint Tablosu
| Yöntem | Yol | Açıklama | Başarı Kodu | Hata Kodları |
| :--- | :--- | :--- | :--- | :--- |
| GET | `/` | API tanıtımı ve endpoint listesi | 200 | — |
| GET | `/api/saatler` | Tüm kayıtları listeler (`?q=` ile modelde büyük/küçük harf duyarsız arama) | 200 | — |
| GET | `/api/saatler/<id>` | ID'ye göre tek saat getirir | 200 | 404 |
| POST | `/api/saatler` | Yeni saat kaydı ekler | 201 | 400 |
| PUT | `/api/saatler/<id>` | Mevcut saat kaydını günceller | 200 | 400, 404 |
| DELETE | `/api/saatler/<id>` | Saat kaydını siler | 204 | 404 |

## GitHub Bağlantısı
- [https://github.com/Aybars74/saat-api](https://github.com/Aybars74/saat-api)