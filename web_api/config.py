from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOADS_DIR = PROJECT_ROOT / "uploads"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TIMESTAMP_FORMAT = "%Y%m%dT%H%M%S"
ALLOWED_SUFFIX = ".pptx"
HOST = "127.0.0.1"
PORT = 8000
