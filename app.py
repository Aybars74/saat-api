from datetime import datetime
from flask import Flask, jsonify, request
from werkzeug.exceptions import BadRequest, NotFound
from db import get_db_connection, init_db

app = Flask(__name__)
CURRENT_YEAR = datetime.now().year


def parse_json_body():
    """İstek gövdesini güvenli şekilde JSON olarak okur; geçersizse None döner."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


def validate_saat(data, is_update=False):
    """Saat verisini doğrular; (temiz_veri, hata_mesaji) döndürür."""
    errors = []
    cleaned = {}

    if not is_update or "model" in data:
        model = data.get("model")
        if not isinstance(model, str) or not model.strip():
            errors.append("model alanı zorunludur ve boş olamaz.")
        elif len(model.strip()) > 200:
            errors.append("model alanı en fazla 200 karakter olabilir.")
        else:
            cleaned["model"] = model.strip()

    if not is_update or "marka" in data:
        marka = data.get("marka")
        if not isinstance(marka, str) or not marka.strip():
            errors.append("marka alanı zorunludur ve boş olamaz.")
        else:
            cleaned["marka"] = marka.strip()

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
    elif not is_update:
        cleaned["cikis_yili"] = None

    if is_update and not cleaned and not errors:
        errors.append("Güncellenecek en az bir geçerli alan gönderilmelidir.")

    if errors:
        return None, " ".join(errors)
    return cleaned, None


@app.errorhandler(BadRequest)
def handle_bad_request(e):
    return jsonify({"hata": "Geçersiz JSON veya hatalı istek."}), 400


@app.errorhandler(NotFound)
def handle_not_found(e):
    return jsonify({"hata": "İstenen kaynak bulunamadı."}), 404


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    return jsonify({"hata": "Sunucuda beklenmeyen bir hata oluştu."}), 500


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "api": "Saat Koleksiyonu API",
        "aciklama": "Kişisel kol saati koleksiyonunu yönetmek ve model bazlı aramak için REST API.",
        "endpoints": [
            {"yontem": "GET", "yol": "/", "aciklama": "API tanıtımı ve endpoint listesi"},
            {"yontem": "GET", "yol": "/api/saatler", "aciklama": "Tüm saatleri listeler (?q= ile modelde arama)"},
            {"yontem": "GET", "yol": "/api/saatler/<id>", "aciklama": "ID'ye göre tek saat getirir"},
            {"yontem": "POST", "yol": "/api/saatler", "aciklama": "Yeni saat kaydı ekler"},
            {"yontem": "PUT", "yol": "/api/saatler/<id>", "aciklama": "Mevcut saat kaydını günceller"},
            {"yontem": "DELETE", "yol": "/api/saatler/<id>", "aciklama": "Saat kaydını siler"},
        ]
    }), 200


@app.route("/api/saatler", methods=["GET"])
def list_saatler():
    q = request.args.get("q", "").strip()
    conn = get_db_connection()
    try:
        if q:
            rows = conn.execute(
                "SELECT * FROM saat WHERE LOWER(model) LIKE LOWER(?) ORDER BY id ASC",
                (f"%{q}%",),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM saat ORDER BY id ASC").fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        conn.close()


@app.route("/api/saatler/<int:saat_id>", methods=["GET"])
def get_saat(saat_id):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM saat WHERE id = ?", (saat_id,)).fetchone()
        if row is None:
            return jsonify({"hata": "Saat bulunamadı."}), 404
        return jsonify(dict(row)), 200
    finally:
        conn.close()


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


@app.route("/api/saatler/<int:saat_id>", methods=["PUT"])
def update_saat(saat_id):
    data = parse_json_body()
    if data is None:
        return jsonify({"hata": "Geçersiz JSON gövdesi."}), 400

    cleaned, error = validate_saat(data, is_update=True)
    if error:
        return jsonify({"hata": error}), 400

    conn = get_db_connection()
    try:
        existing = conn.execute("SELECT * FROM saat WHERE id = ?", (saat_id,)).fetchone()
        if existing is None:
            return jsonify({"hata": "Güncellenecek saat bulunamadı."}), 404

        new_model = cleaned.get("model", existing["model"])
        new_marka = cleaned.get("marka", existing["marka"])
        new_yil = cleaned.get("cikis_yili", existing["cikis_yili"])

        conn.execute(
            "UPDATE saat SET model = ?, marka = ?, cikis_yili = ? WHERE id = ?",
            (new_model, new_marka, new_yil, saat_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM saat WHERE id = ?", (saat_id,)).fetchone()
        return jsonify(dict(updated)), 200
    finally:
        conn.close()


@app.route("/api/saatler/<int:saat_id>", methods=["DELETE"])
def delete_saat(saat_id):
    conn = get_db_connection()
    try:
        existing = conn.execute("SELECT id FROM saat WHERE id = ?", (saat_id,)).fetchone()
        if existing is None:
            return jsonify({"hata": "Silinecek saat bulunamadı."}), 404

        conn.execute("DELETE FROM saat WHERE id = ?", (saat_id,))
        conn.commit()
        return "", 204
    finally:
        conn.close()


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)