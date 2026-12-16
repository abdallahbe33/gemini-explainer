import json
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename

from web_api.config import (
    ALLOWED_SUFFIX,
    HOST,
    OUTPUTS_DIR,
    PORT,
    TIMESTAMP_FORMAT,
    UPLOADS_DIR,
)

STATUS_DONE = "done"
STATUS_PENDING = "pending"
STATUS_NOT_FOUND = "not found"
FILENAME_SEPARATOR = "_"

app = Flask(__name__)


def create_app() -> Flask:
    UPLOADS_DIR.mkdir(exist_ok=True)
    OUTPUTS_DIR.mkdir(exist_ok=True)
    return app


@app.post("/upload")
def upload():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify(error="No file was uploaded"), 400
    if Path(file.filename).suffix.lower() != ALLOWED_SUFFIX:
        return jsonify(error=f"File must be a {ALLOWED_SUFFIX} file"), 400

    uid = str(uuid.uuid4())
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    safe_name = secure_filename(file.filename)
    file.save(UPLOADS_DIR / FILENAME_SEPARATOR.join((uid, timestamp, safe_name)))
    return jsonify(uid=uid)


@app.get("/status/<uid>")
def status(uid: str):
    upload_path = _find_upload(uid)
    if upload_path is None:
        return jsonify(status=STATUS_NOT_FOUND, filename=None, timestamp=None, explanation=None), 404

    _, timestamp, filename = upload_path.name.split(FILENAME_SEPARATOR, 2)
    explanation = _read_explanation(uid)
    return jsonify(
        status=STATUS_DONE if explanation is not None else STATUS_PENDING,
        filename=filename,
        timestamp=datetime.strptime(timestamp, TIMESTAMP_FORMAT).isoformat(),
        explanation=explanation,
    )


def _find_upload(uid: str) -> Path | None:
    try:
        uuid.UUID(uid)
    except ValueError:
        return None
    matches = sorted(UPLOADS_DIR.glob(f"{uid}{FILENAME_SEPARATOR}*"))
    return matches[0] if matches else None


def _read_explanation(uid: str) -> list | None:
    output_path = OUTPUTS_DIR / f"{uid}.json"
    if not output_path.is_file():
        return None
    return json.loads(output_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    create_app().run(host=HOST, port=PORT)
