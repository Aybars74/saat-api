# Yapay Zekâ Kullanım Kaydı

## Kullanılan Araçlar
- Gemini (proje planlama, SQLite şeması, Flask REST API geliştirme, pytest test senaryoları ve hata ayıklama)

## Prompt Kayıtları

### Prompt 1 — Plan ve Endpoint Tasarımı
- **Tarih:** 22.12.2026
- **Araç:** Gemini
- **Amaç:** BPR281 şartnamesine uygun konu seçimi, veritabanı alanları ve REST endpoint tasarımını netleştirmek.
- **Prompt (Tam Metin):** `saat yapalım` (Öncesinde şartname PDF'i yüklenerek "kanka yine final projesi var bu sefer python programlama yine birlikte yapalım" ve konu seçimi için "ya da farklı konu seçelim" yazıldı.)
- **Yanıt Özeti:** `saat` kaynağı için `id`, `model`, `marka`, `cikis_yili` ve `olusturma` alanları ile 6 temel REST endpoint (`GET /`, `GET /api/saatler`, `GET /api/saatler/<id>`, `POST`, `PUT`, `DELETE`) tanımlandı.
- **Karar ve Gerekçe:** Kabul edildi. Şartnamedeki `kitap` modeline birebir yapısal benzerlik taşıdığı ve kişisel ilgi alanıma uygun olduğu için tercih edildi.

### Prompt 2 — Veritabanı Şeması ve Bağlantı Katmanı
- **Tarih:** 22.12.2026
- **Araç:** Gemini
- **Amaç:** SQLite tablo şemasını (`schema.sql`) ve test veritabanından ayrılabilen bağlantı yapısını (`db.py`) oluşturmak.
- **Prompt (Tam Metin):** `schema.sql ve db.py dosyalarını oluşturdum ve yazdım ama requirements.txt bunu da terminale yazdım`
- **Yanıt Özeti:** `SAAT_DB_PATH` ortam değişkeniyle gerçek veritabanından ayrı test veritabanı kullanmayı destekleyen `get_db_connection()` ve `init_db()` fonksiyonları onaylandı; bir sonraki adım olan `app.py` yapısına geçildi.
- **Karar ve Gerekçe:** Kabul edildi. `finally: conn.close()` kullanımıyla bağlantıların güvenle kapatılması ve test izolasyonu sağlandı.

### Prompt 3 — Flask REST API, Doğrulama ve Hata Yönetimi
- **Tarih:** 22.12.2026
- **Araç:** Gemini
- **Amaç:** CRUD endpoint'lerini, girdi doğrulama kurallarını ve JSON hata yönetimini `app.py` içinde kurmak.
- **Prompt (Tam Metin):** `böyle bişey oldu` (Tarayıcıda `GET /` JSON çıktısının ekran görüntüsü paylaşıldı.)
- **Yanıt Özeti:** API'nin hatasız çalıştığı doğrulandı; JSON çıktısında Türkçe karakterlerin `\u015f` gibi kaçış dizileri yerine okunaklı görünmesi için `app.json.ensure_ascii = False` satırı önerildi.
- **Karar ve Gerekçe:** Kabul edildi ve `app.py`'ye eklendi. Rapordaki ekran görüntülerinde Türkçe karakterlerin düzgün görünmesi sağlandı.

### Prompt 4 — Otomatik Testlerin (pytest) Yazılması
- **Tarih:** 22.12.2026
- **Araç:** Gemini
- **Amaç:** T1–T10 test senaryolarının tamamını kapsayan ve ayrı test DB kullanan `tests/test_api.py` dosyasını oluşturmak.
- **Prompt (Tam Metin):** `geçelim`
- **Yanıt Özeti:** `tmp_path` ve `monkeypatch` kullanan `client` fixture'ı ile T1–T10 senaryolarının her biri için ayrı bir pytest fonksiyonu üretildi.
- **Karar ve Gerekçe:** Kabul edildi. Tüm testler gerçek `saatler.db` dosyasını bozmadan çalıştığı için şartnameye tam uyum sağlandı.

### Prompt 5 — Test Çalıştırma Sorununun Giderilmesi
- **Tarih:** 22.12.2026
- **Araç:** Gemini
- **Amaç:** Terminalde `pytest -v` komutunun çalışmama nedenini bulup çözmek.
- **Prompt (Tam Metin):** `çıkmadı` (Ardından terminal ekran görüntüsü paylaşıldı.)
- **Yanıt Özeti:** Aynı terminalde `python app.py` sunucusunun hâlâ açık olduğu ve terminali kilitlediği tespit edildi; `Ctrl + C` ile sunucuyu durdurup `python -m pytest -v` çalıştırılması önerildi.
- **Karar ve Gerekçe:** Kabul edildi. Sunucu durdurulduktan sonra 10 testin tamamı başarıyla geçti (`10 passed`).

---

## Kod Açıklamaları

### 1. Bir Route Fonksiyonu (`app.py` — `create_saat`)
```python
@app.route("/api/saatler", methods=["POST"])
def create_saat():
    data = parse_json_body()
    if data is None:
        return jsonify({"hata": "Geçersiz JSON gövdesi."}), 400

    cleaned, error = validate_saat(data, is_update=False)
    if error:
        return jsonify({"hata": error}), 400

    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO saat (model, marka, cikis_yili) VALUES (?, ?, ?)",
            (cleaned["model"], cleaned["marka"], cleaned["cikis_yili"]),
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM saat WHERE id = ?", (new_id,)).fetchone()
        return jsonify(dict(row)), 201
    finally:
        conn.close()
        ```
Bu fonksiyon `POST /api/saatler` isteğini karşılar. Önce `parse_json_body()` ile gelen isteğin geçerli bir JSON sözlüğü olup olmadığını kontrol eder; geçersizse `400` hata kodu döndürür. Ardından `validate_saat()` ile `model`, `marka` ve isteğe bağlı `cikis_yili` alanlarını doğrular; hata varsa yine `400` ve JSON hata mesajı döner. Veriler geçerliyse SQLite bağlantısı açılır, kayıt parametreli `INSERT` sorgusuyla eklenir, `conn.commit()` ile kalıcı hale getirilir ve eklenen satır `201 Created` koduyla JSON olarak döndürülür. `finally` bloğundaki `conn.close()` sayesinde hata oluşsa bile veritabanı bağlantısı güvenle kapatılır.

### 2. Bir Doğrulama Koşulu (`app.py` — `validate_saat`)
```python
    if "cikis_yili" in data:
        yil = data.get("cikis_yili")
        if yil is None or yil == "":
            cleaned["cikis_yili"] = None
        elif isinstance(yil, bool) or not isinstance(yil, int):
            errors.append("cikis_yili tam sayı olmalıdır.")
        elif yil < 1900 or yil > CURRENT_YEAR:
            errors.append(f"cikis_yili 1900 ile {CURRENT_YEAR} arasında olmalıdır.")
        else:
            cleaned["cikis_yili"] = yil
```
Bu koşul, isteğe bağlı `cikis_yili` alanı gönderildiğinde verinin tutarlılığını kontrol eder. Alan boş (`None` veya `""`) bırakılırsa veritabanına `NULL` olarak yazılmak üzere kabul edilir. `isinstance(yil, bool)` kontrolü, Python'da `bool` türünün `int`'in alt sınıfı olması nedeniyle `True`/`False` değerlerinin yıl olarak kabul edilmesini engeller. Son olarak yılın `1900` ile içinde bulunulan yıl (`CURRENT_YEAR`) arasında olup olmadığı denetlenir; kurala uymayan değerler hata listesine eklenir ve API istemciye `400 Bad Request` döndürür.