import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests

from explainer_client import ExplainerClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEMO_PPTX = PROJECT_ROOT / "tests" / "demo.pptx"

TEST_PORT = 8765
BASE_URL = f"http://127.0.0.1:{TEST_PORT}"
TEST_POLL_INTERVAL_SECONDS = 1
STARTUP_TIMEOUT_SECONDS = 10

requires_api_key = pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY"), reason="GEMINI_API_KEY is not set"
)


def wait_for(condition, timeout: float, interval: float = 0.5) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(interval)
    return condition()


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    return tmp_path


@pytest.fixture
def test_env(data_dir: Path) -> dict:
    return {
        **os.environ,
        "EXPLAINER_DATA_DIR": str(data_dir),
        "EXPLAINER_API_PORT": str(TEST_PORT),
        "EXPLAINER_POLL_INTERVAL": str(TEST_POLL_INTERVAL_SECONDS),
    }


@pytest.fixture
def api(test_env: dict):
    process = _start(["-m", "web_api.app"], test_env)
    try:
        if not wait_for(lambda: _api_is_up(process), STARTUP_TIMEOUT_SECONDS, interval=0.2):
            pytest.fail("The web API did not start")
        yield ExplainerClient(BASE_URL)
    finally:
        _stop(process)


@pytest.fixture
def explainer_service(test_env: dict):
    process = _start(["-m", "explainer.service"], test_env)
    try:
        yield process
    finally:
        _stop(process)


def _start(args: list[str], env: dict) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, *args], cwd=PROJECT_ROOT, env=env)


def _stop(process: subprocess.Popen) -> None:
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def _api_is_up(process: subprocess.Popen) -> bool:
    if process.poll() is not None:
        pytest.fail(f"The web API exited with code {process.returncode}")
    try:
        requests.get(f"{BASE_URL}/status/startup-check", timeout=1)
    except requests.ConnectionError:
        return False
    return True
