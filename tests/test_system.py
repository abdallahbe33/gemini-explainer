import os
import subprocess
import sys
from pathlib import Path

import pytest


def requires_api_key(func):
    return pytest.mark.skipif(
        not os.getenv("GEMINI_API_KEY"),
        reason="GEMINI_API_KEY is not set",
    )(func)


TESTS_DIR = Path(__file__).parent
PROJECT_ROOT = TESTS_DIR.parent
DEMO_PPTX = TESTS_DIR / "demo.pptx"
DEMO_JSON = TESTS_DIR / "demo.json"


@pytest.fixture
def clean_output():
    DEMO_JSON.unlink(missing_ok=True)
    yield DEMO_JSON
    DEMO_JSON.unlink(missing_ok=True)


@requires_api_key
def test_explainer_creates_json(clean_output):
    result = subprocess.run(
        [sys.executable, "-m", "explainer.main", str(DEMO_PPTX)],
        cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=300,
    )
    assert result.returncode == 0, result.stderr
    assert clean_output.is_file()