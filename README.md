# Gemini Explainer
Explains PowerPoint presentations slide by slide using Google's Gemini API.

## Setup
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key"

What it does: one or two sentences.
Requirements: Python 3.10+ and a Gemini API key from AI Studio.
Setup: python3 -m venv .venv, source .venv/bin/activate, pip install -r requirements.txt, export GEMINI_API_KEY=...
Usage: python -m explainer.main path/to/file.pptx [-o output.json] [-v]
Output format: a short JSON example (slide, explanation, error)
Running tests: pytest -v, and a note that the test is skipped without an API key.
Project structure: the explainer/ file tree, with one line per file.
Notes: you use google-genai because google-generativeai is deprecated; the model is configured in config.py; and there are a concurrency limit, a timeout and 429 retries for the free tier.