"""Construction of the prompts sent to Gemini."""

PROMPT_TEMPLATE = """You are a patient teacher helping a beginner software developer.
Explain the following presentation slide clearly and simply.
Explain the ideas; do not just summarize or repeat the text.
Add a short example if it helps understanding.
Answer in plain text without markdown, in a few short paragraphs.

Slide {slide_number}:
\"\"\"
{slide_text}
\"\"\""""


def build_prompt(slide_number: int, slide_text: str) -> str:
    """Return the Gemini prompt for a single slide."""
    return PROMPT_TEMPLATE.format(slide_number=slide_number, slide_text=slide_text)
