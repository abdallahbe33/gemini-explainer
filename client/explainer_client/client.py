from pathlib import Path

import requests

from explainer_client.status import Status

DEFAULT_BASE_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT_SECONDS = 10
UPLOAD_FIELD = "file"


class ExplainerClientError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(f"{status_code}: {message}")
        self.status_code = status_code
        self.message = message


class ExplainerClient:
    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: float = DEFAULT_TIMEOUT_SECONDS) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def upload(self, path: str | Path) -> str:
        path = Path(path)
        with path.open("rb") as file:
            response = requests.post(
                f"{self._base_url}/upload",
                files={UPLOAD_FIELD: (path.name, file)},
                timeout=self._timeout,
            )
        return self._parse(response)["uid"]

    def status(self, uid: str) -> Status:
        response = requests.get(f"{self._base_url}/status/{uid}", timeout=self._timeout)
        return Status.from_json(self._parse(response))

    @staticmethod
    def _parse(response: requests.Response) -> dict:
        if not response.ok:
            raise ExplainerClientError(response.status_code, _error_message(response))
        return response.json()


def _error_message(response: requests.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        return response.reason or "Unknown error"
    return data.get("error") or data.get("status") or response.reason or "Unknown error"
