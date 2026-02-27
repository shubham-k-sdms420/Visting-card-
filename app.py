from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import csv
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

CSV_PATH = os.path.join(os.path.dirname(__file__), "leads.csv")


def ensure_csv_header():
    exists = os.path.exists(CSV_PATH)
    if not exists:
        with open(CSV_PATH, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "timestamp",
                    "name",
                    "industry",
                    "company",
                    "email",
                    "phone",
                    "source",
                ]
            )


@app.route("/submit_lead", methods=["POST"])
def submit_lead():
    data = request.get_json(force=True) or {}

    name = (data.get("name") or "").strip()
    industry = (data.get("industry") or "").strip()
    company = (data.get("company") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()
    source = (data.get("source") or "visiting-card-ai").strip()

    if not name or not industry or not company or not email or not phone:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "Missing required fields",
                    "missing": {
                        "name": bool(name),
                        "industry": bool(industry),
                        "company": bool(company),
                        "email": bool(email),
                        "phone": bool(phone),
                    },
                }
            ),
            400,
        )

    ensure_csv_header()

    with open(CSV_PATH, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                datetime.utcnow().isoformat(),
                name,
                industry,
                company,
                email,
                phone,
                source,
            ]
        )

    return jsonify({"ok": True})


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/")
def index():
    # Serve the main landing page
    return send_from_directory(os.path.dirname(__file__), "index.html")


@app.get("/<path:path>")
def static_files(path: str):
    # Serve other static assets in the same folder (images, etc.)
    if os.path.exists(os.path.join(os.path.dirname(__file__), path)):
        return send_from_directory(os.path.dirname(__file__), path)
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8082, debug=True)

