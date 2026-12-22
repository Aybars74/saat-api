import pytest
from app import app
from db import init_db


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Her test için gerçek veriden ayrı, temiz bir geçici SQLite veritabanı kurar."""
    test_db = str(tmp_path / "test_saatler.db")
    monkeypatch.setenv("SAAT_DB_PATH", test_db)
    init_db(test_db)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_t1_bos_liste(client):
    """T1: Veri yokken GET /api/saatler 200 ve boş dizi döndürmeli."""
    res = client.get("/api/saatler")
    assert res.status_code == 200
    assert res.get_json() == []


def test_t2_gecerli_post(client):
    """T2: Geçerli saat verisiyle POST 201 ve oluşturulan kaydı döndürmeli."""
    payload = {"model": "PRX Powermatic 80", "marka": "Tissot", "cikis_yili": 2021}
    res = client.post("/api/saatler", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert "id" in data
    assert data["model"] == "PRX Powermatic 80"
    assert data["marka"] == "Tissot"
    assert data["cikis_yili"] == 2021


def test_t3_eksik_model_post(client):
    """T3: POST'ta zorunlu model alanı yoksa 400 ve JSON hata mesajı dönmeli."""
    payload = {"marka": "Casio", "cikis_yili": 2020}
    res = client.post("/api/saatler", json=payload)
    assert res.status_code == 400
    data = res.get_json()
    assert "hata" in data


def test_t4_olmayan_id_get(client):
    """T4: Var olmayan id için GET /api/saatler/9999 404 döndürmeli."""
    res = client.get("/api/saatler/9999")
    assert res.status_code == 404
    assert "hata" in res.get_json()


def test_t5_put_ve_get_dogrulama(client):
    """T5: PUT ile marka alanı değiştirildiğinde 200 dönmeli ve GET'te güncellenmiş görünmeli."""
    post_res = client.post("/api/saatler", json={"model": "MTP-B145D", "marka": "Casio"})
    saat_id = post_res.get_json()["id"]

    put_res = client.put(f"/api/saatler/{saat_id}", json={"marka": "Casio Vintage"})
    assert put_res.status_code == 200

    get_res = client.get(f"/api/saatler/{saat_id}")
    assert get_res.status_code == 200
    assert get_res.get_json()["marka"] == "Casio Vintage"
    assert get_res.get_json()["model"] == "MTP-B145D"


def test_t6_delete_ve_get_404(client):
    """T6: DELETE 204 döndürmeli, ardından aynı id ile yapılan GET 404 vermeli."""
    post_res = client.post("/api/saatler", json={"model": "Seiko 5", "marka": "Seiko"})
    saat_id = post_res.get_json()["id"]

    del_res = client.delete(f"/api/saatler/{saat_id}")
    assert del_res.status_code == 204

    get_res = client.get(f"/api/saatler/{saat_id}")
    assert get_res.status_code == 404


def test_t7_arama_buyuk_kucuk_harf_duyarsiz(client):
    """T7: ?q= ile modelin bir parçası (karışık harf) arandığında yalnızca eşleşenler dönmeli."""
    client.post("/api/saatler", json={"model": "PRX Powermatic", "marka": "Tissot"})
    client.post("/api/saatler", json={"model": "MTP-B145D", "marka": "Casio"})

    res = client.get("/api/saatler?q=pRx")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]["model"] == "PRX Powermatic"


def test_t8_kalicilik_yeniden_baslatma(tmp_path, monkeypatch):
    """T8: Uygulama/istemci yeniden başlatıldığında veritabanındaki kayıtlar korunmalı."""
    db_file = str(tmp_path / "kalicilik.db")
    monkeypatch.setenv("SAAT_DB_PATH", db_file)
    init_db(db_file)

    with app.test_client() as client1:
        post_res = client1.post("/api/saatler", json={"model": "Elegance EM345", "marka": "Momentus"})
        assert post_res.status_code == 201

    with app.test_client() as client2:
        get_res = client2.get("/api/saatler")
        assert get_res.status_code == 200
        data = get_res.get_json()
        assert len(data) == 1
        assert data[0]["model"] == "Elegance EM345"


def test_t9_bozuk_json_post(client):
    """T9: Bozuk JSON gövdesiyle POST isteği 400 döndürmeli."""
    res = client.post(
        "/api/saatler",
        data="{bozuk json",
        content_type="application/json",
    )
    assert res.status_code == 400
    assert "hata" in res.get_json()


def test_t10_ana_endpoint(client):
    """T10: GET / 200 döndürmeli ve API adı ile endpoint listesini içermeli."""
    res = client.get("/")
    assert res.status_code == 200
    data = res.get_json()
    assert "api" in data
    assert isinstance(data.get("endpoints"), list)
    assert len(data["endpoints"]) >= 6