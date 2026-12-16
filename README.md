# Gemini Explainer

Explains PowerPoint presentations slide by slide using Google's Gemini API.
Upload a `.pptx` through a web API, and get a beginner-friendly explanation of every slide back as JSON.

## Architecture

The system has three separate components. They never import each other's code;
they only share an interface (folders, filename formats and HTTP endpoints).

| Component | Folder | Job |
|---|---|---|
| Web API | `web_api/` | Flask server: receives uploads and reports their status |
| Explainer | `explainer/` | Runs forever: finds new uploads, explains them with Gemini, saves the output |
| Python client | `client/` | Installable package for talking to the Web API from Python |

```
user ──HTTP──► Web API ──saves──► uploads/<uid>_<timestamp>_<name>.pptx
                  ▲                              │
                  │                   Explainer (checks every 10 s)
                  │                              ▼
                  └────reads──── outputs/<uid>.json
```

An upload is processed only once: it is "new" as long as `outputs/<uid>.json` does not exist.
Output files are written to a temporary file first and then renamed, so the API never reads a half-written file.

## Setup

Requires Python 3.10+ and a Gemini API key from [Google AI Studio](https://aistudio.google.com/).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key"
```

`requirements.txt` also installs the Python client in editable mode (`-e ./client`).

## Running the system

Run each component in its own terminal (with the venv active):

```bash
python -m web_api.app          # Web API on http://127.0.0.1:8000
python -m explainer.service    # Explainer (needs GEMINI_API_KEY)
```

Explaining a single file without the server (the Part 1 command line tool):

```bash
python -m explainer.main path/to/lecture.pptx [-o output.json] [-v]
```

## Web API

### `POST /upload`

Send the presentation as the form field `file`. Only `.pptx` files are accepted.

```bash
curl -F "file=@tests/demo.pptx" http://127.0.0.1:8000/upload
```
```json
{"uid": "3f2a9c1e-1b2c-4d5e-8f90-123456789abc"}
```

### `GET /status/<uid>`

```bash
curl http://127.0.0.1:8000/status/3f2a9c1e-1b2c-4d5e-8f90-123456789abc
```
```json
{
  "status": "done",
  "filename": "demo.pptx",
  "timestamp": "2026-12-16T18:51:00",
  "explanation": [
    {"slide": 1, "explanation": "This slide introduces recursion...", "error": null}
  ]
}
```

`status` is `"done"`, `"pending"` or `"not found"`. An unknown UID returns HTTP 404.
`explanation` is `null` until the upload is done. A slide that failed has `"explanation": null` and its error message in `"error"`.

## Python client

```python
from explainer_client import ExplainerClient

client = ExplainerClient("http://127.0.0.1:8000")
uid = client.upload("tests/demo.pptx")
status = client.status(uid)
if status.is_done():
    print(status.explanation)
```

Error responses raise `ExplainerClientError` with the HTTP `status_code` and the API's message.
To use the client in another project: `pip install --editable path/to/client`.

## Tests

```bash
pytest -v
```

The tests start their own Web API and Explainer processes on port 8765, using a temporary data folder,
so they never touch your real `uploads/` and `outputs/`. Tests that call Gemini are skipped when `GEMINI_API_KEY` is not set.

## Logs

Each component writes to its own log file. A new file starts every midnight, and the last 5 days are kept.

```
logs/
├── web_api/web_api.log        # uploads, unknown UIDs, and every HTTP request
└── explainer/explainer.log    # start/stop, each processed upload and its duration, errors
```

## Configuration

| Environment variable | Default | Meaning |
|---|---|---|
| `GEMINI_API_KEY` | (required) | Gemini API key |
| `EXPLAINER_DATA_DIR` | project folder | Where `uploads/`, `outputs/` and `logs/` are created |
| `EXPLAINER_API_PORT` | `8000` | Web API port |
| `EXPLAINER_POLL_INTERVAL` | `10` | Seconds between Explainer checks |

Model, timeout, concurrency and retry settings are in `explainer/config.py`.

## Notes

- Uses the `google-genai` SDK, because the older `google-generativeai` package is deprecated.
- Gemini requests run concurrently, limited to 3 at a time for the free tier, with a 60-second timeout and automatic retries on rate limits (HTTP 429).
- Port 5000 is avoided because macOS uses it for AirPlay Receiver.
