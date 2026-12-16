# explainer-client

Python client for the Gemini Explainer web API.

```bash
pip install --editable client
```

```python
from explainer_client import ExplainerClient

client = ExplainerClient("http://127.0.0.1:8000")
uid = client.upload("lecture.pptx")
status = client.status(uid)
if status.is_done():
    print(status.explanation)
```

`upload` returns the UID. `status` returns a `Status` with `status`, `filename`,
`timestamp` (a `datetime`) and `explanation`, plus `is_done()` and `is_pending()`.
Error responses raise `ExplainerClientError` with the HTTP `status_code` and the API's message.
