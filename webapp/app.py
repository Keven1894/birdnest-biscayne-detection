from __future__ import annotations

import os
import uuid
from pathlib import Path

from flask import Flask, jsonify, render_template, request, url_for
from werkzeug.utils import secure_filename

from predictor import BirdNestPredictor


def _get_env(name: str, default: str) -> str:
    v = os.environ.get(name)
    return v if v is not None and v != "" else default


def _get_env_float(name: str, default: float) -> float:
    v = os.environ.get(name)
    return float(v) if v not in (None, "") else default


def _get_env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v not in (None, "") else default


DEFAULT_MODEL = os.path.join(os.path.dirname(__file__), "models", "best.pt")

MODEL_PATH = _get_env("BIRDNEST_MODEL_PATH", DEFAULT_MODEL)
CONF = _get_env_float("BIRDNEST_CONF", 0.25)
IMGSZ = _get_env_int("BIRDNEST_IMG_SIZE", 1280)
MAX_MB = _get_env_int("MAX_CONTENT_LENGTH_MB", 32)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
RESULTS_DIR = STATIC_DIR / "results"

ALLOWED_EXTS = {".jpg", ".jpeg", ".png"}

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__, static_folder=str(STATIC_DIR), template_folder=str(BASE_DIR / "templates"))
app.config["MAX_CONTENT_LENGTH"] = MAX_MB * 1024 * 1024  # MB limit

# Support deployment under a URL prefix (e.g., /birdnest)
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)


predictor = BirdNestPredictor(model_path=MODEL_PATH, conf=CONF, imgsz=IMGSZ)


def _allowed_file(filename: str) -> bool:
    ext = Path(filename).suffix.lower()
    return ext in ALLOWED_EXTS


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        model_path="FIU GIS Center BirdNest Project - Latest Model",
        conf=CONF,
        imgsz=IMGSZ,
    )


@app.route("/", methods=["POST"])
def upload_and_predict():
    model_display = "FIU GIS Center BirdNest Project - Latest Model"
    
    if "file" not in request.files:
        return render_template("index.html", error="No file part.", model_path=model_display, conf=CONF, imgsz=IMGSZ), 400

    f = request.files["file"]
    if not f or f.filename == "":
        return render_template("index.html", error="No selected file.", model_path=model_display, conf=CONF, imgsz=IMGSZ), 400

    if not _allowed_file(f.filename):
        return (
            render_template(
                "index.html",
                error="Unsupported file type. Please upload a JPG or PNG image.",
                model_path=model_display,
                conf=CONF,
                imgsz=IMGSZ,
            ),
            400,
        )

    # Store upload
    ext = Path(f.filename).suffix.lower()
    uid = uuid.uuid4().hex
    safe_name = secure_filename(Path(f.filename).stem)[:60] or "upload"
    upload_name = f"{safe_name}-{uid}{ext}"
    upload_path = UPLOAD_DIR / upload_name
    f.save(str(upload_path))

    # Predict + write results
    artifact = predictor.predict_image(upload_path, RESULTS_DIR, base_name=f"{safe_name}-{uid}")

    labeled_url = url_for("static", filename=artifact.labeled_relpath)
    json_url = url_for("static", filename=artifact.json_relpath)

    return render_template(
        "index.html",
        processed_image_url=labeled_url,
        json_url=json_url,
        summary=artifact.summary,
        model_path=model_display,
        conf=CONF,
        imgsz=IMGSZ,
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    if "file" not in request.files:
        return jsonify({"error": "missing file"}), 400

    f = request.files["file"]
    if not f or f.filename == "":
        return jsonify({"error": "empty filename"}), 400

    if not _allowed_file(f.filename):
        return jsonify({"error": "unsupported file type"}), 400

    ext = Path(f.filename).suffix.lower()
    uid = uuid.uuid4().hex
    safe_name = secure_filename(Path(f.filename).stem)[:60] or "upload"
    upload_name = f"{safe_name}-{uid}{ext}"
    upload_path = UPLOAD_DIR / upload_name
    f.save(str(upload_path))

    artifact = predictor.predict_image(upload_path, RESULTS_DIR, base_name=f"{safe_name}-{uid}")

    return jsonify(
        {
            "model_path": MODEL_PATH,
            "conf": CONF,
            "imgsz": IMGSZ,
            "summary": artifact.summary,
            "labeled_image_url": url_for("static", filename=artifact.labeled_relpath, _external=True),
            "result_json_url": url_for("static", filename=artifact.json_relpath, _external=True),
        }
    )


if __name__ == "__main__":
    # For deployment, set debug=0 and use a WSGI server.
    app.run(host="0.0.0.0", port=5000, debug=True)


