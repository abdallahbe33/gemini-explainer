"""Settings for the explainer."""

MODEL_NAME = "gemini-3.5-flash-lite"
API_KEY_ENV_VAR = "GEMINI_API_KEY"
REQUEST_TIMEOUT_SECONDS = 60
MAX_CONCURRENT_REQUESTS = 3  # keep low for the free tier
MAX_RETRIES = 3  # attempts per request when rate limited (HTTP 429)
RETRY_BASE_DELAY_SECONDS = 5  # doubles each retry: 5, 10, 20
RATE_LIMIT_STATUS_CODE = 429
