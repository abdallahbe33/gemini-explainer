"""Settings for the explainer."""

import os
from pathlib import Path

MODEL_NAME = "gemini-3.5-flash-lite"
API_KEY_ENV_VAR = "GEMINI_API_KEY"
REQUEST_TIMEOUT_SECONDS = 60
MAX_CONCURRENT_REQUESTS = 3  # keep low for the free tier
MAX_RETRIES = 3  # attempts per request when rate limited (HTTP 429)
RETRY_BASE_DELAY_SECONDS = 5  # doubles each retry: 5, 10, 20
RATE_LIMIT_STATUS_CODE = 429

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("EXPLAINER_DATA_DIR", PROJECT_ROOT))
UPLOADS_DIR = DATA_DIR / "uploads"
OUTPUTS_DIR = DATA_DIR / "outputs"
UPLOAD_SUFFIX = ".pptx"
OUTPUT_SUFFIX = ".json"
UPLOAD_NAME_SEPARATOR = "_"
POLL_INTERVAL_SECONDS = float(os.getenv("EXPLAINER_POLL_INTERVAL", "10"))

LOGS_DIR = DATA_DIR / "logs" / "explainer"
LOG_FILE = LOGS_DIR / "explainer.log"
LOG_BACKUP_DAYS = 5
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
