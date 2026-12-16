import json
import logging
import re
import uuid
from datetime import datetime
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename

from web_api.config import (
    ALLOWED_SUFFIX,
    HOST,
    LOG_BACKUP_DAYS,
    LOG_FILE,
    LOG_FORMAT,
    LOGS_DIR,
    OUTPUTS_DIR,
    PORT,
    TIMESTAMP_FORMAT,
    UPLOADS_DIR,
)

STATUS_DONE = "done"
STATUS_PENDING = "pending"
STATUS_NOT_FOUND = "not found"
FILENAME_SEPARATOR = "_"
TERMINAL_COLOR_CODES = re.compile(r"\x1b\[[0-9;]*m")

logger = logging.getLogger("web_api")
app = Flask(__name__)


def create_app() -> Flask:
    UPLOADS_DIR.mkdir(exist_ok=True)
    OUTPUTS_DIR.mkdir(exist_ok=True)
    return app


@app.post("/upload")
def upload():
    file = request.files.get("file")
    if not file or not file.filename:
        logger.warning("Upload rejected: no file")
        return jsonify(error="No file was uploaded"), 400
    if Path(file.filename).suffix.lower() != ALLOWED_SUFFIX:
        logger.warning("Upload rejected: %s is not a %s file", file.filename, ALLOWED_SUFFIX)
        return jsonify(error=f"File must be a {ALLOWED_SUFFIX} file"), 400

    uid = str(uuid.uuid4())
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    safe_name = secure_filename(file.filename)
    file.save(UPLOADS_DIR / FILENAME_SEPARATOR.join((uid, timestamp, safe_name)))
    logger.info("Saved upload %s (%s)", uid, safe_name)
    return jsonify(uid=uid)


@app.get("/status/<uid>")
def status(uid: str):
    upload_path = _find_upload(uid)
    if upload_path is None:
        logger.warning("Status requested for unknown upload %s", uid)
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


class _PlainTextFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return TERMINAL_COLOR_CODES.sub("", super().format(record))


def _configure_logging() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = TimedRotatingFileHandler(
        LOG_FILE, when="midnight", backupCount=LOG_BACKUP_DAYS, encoding="utf-8"
    )
    file_handler.setFormatter(_PlainTextFormatter(LOG_FORMAT))
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    logging.getLogger().addHandler(file_handler)


def main() -> None:
    _configure_logging()
    create_app().run(host=HOST, port=PORT)


if __name__ == "__main__":
    main()
