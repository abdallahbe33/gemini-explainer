import uuid

from anyio import Path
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
    app.config["UPLOADS_DIR"] = UPLOADS_DIR
    app.config["OUTPUTS_DIR"] = OUTPUTS_DIR
    return app

@app.post("/upload")
def upload():
    file = request.files.get("file")
    if not file:
        return jsonify(error="no file uploaded"), 400
    uid = str(uuid.uuid4())
    if Path(file.filename).suffix.lower() != ALLOWED_SUFFIX:
        return jsonify(error=f"file suffix must be {ALLOWED_SUFFIX}"), 400
    file_path = app.config["UPLOADS_DIR"] / f"{uid}{ALLOWED_SUFFIX}"
    file.save(file_path)
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    safe_name = secure_filename(file.filename)   # from werkzeug.utils import secure_filename
    file_path = UPLOADS_DIR / f"{uid}_{timestamp}_{safe_name}"
    return jsonify(uid=uid, filename=file.filename), 200


@app.get("/status/<uid>")
def status(uid):
    try:
        uuid_obj = uuid.UUID(uid)
    except ValueError:
        return jsonify(error="invalid uid"), 400
    file_path = app.config["UPLOADS_DIR"] / f"{uid}{ALLOWED_SUFFIX}"
    if not file_path.exists():
        return jsonify(error="file not found"), 404
    return jsonify(status="ready"), 200     


if __name__ == "__main__":
    create_app().run(host=HOST, port=PORT)