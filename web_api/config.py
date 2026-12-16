import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("EXPLAINER_DATA_DIR", PROJECT_ROOT))
UPLOADS_DIR = DATA_DIR / "uploads"
OUTPUTS_DIR = DATA_DIR / "outputs"
TIMESTAMP_FORMAT = "%Y%m%dT%H%M%S"
ALLOWED_SUFFIX = ".pptx"
HOST = "127.0.0.1"
PORT = int(os.getenv("EXPLAINER_API_PORT", "8000"))

LOGS_DIR = DATA_DIR / "logs" / "web_api"
LOG_FILE = LOGS_DIR / "web_api.log"
LOG_BACKUP_DAYS = 5
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
