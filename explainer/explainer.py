"""Explain a whole PowerPoint presentation slide by slide with Gemini."""

import asyncio
import json
import logging
from pathlib import Path

from explainer.gemini_client import GeminiClient
from explainer.pptx_parser import extract_slides
from explainer.prompt_builder import build_prompt

logger = logging.getLogger(__name__)

OUTPUT_SUFFIX = ".json"


async def explain_presentation(pptx_path: Path, output_path: Path | None = None) -> Path:
    """Explain every slide that has text and save the results as JSON.

    Slides are sent to Gemini concurrently. A slide that fails is saved with
    its error message instead of stopping the whole run.

    Args:
        pptx_path: Path of the .pptx file to explain.
        output_path: Where to save the JSON. Defaults to the presentation's
            path with a .json extension.

    Returns:
        The path of the saved JSON file.
    """
    if output_path is None:
        output_path = pptx_path.with_suffix(OUTPUT_SUFFIX)

    slides = extract_slides(pptx_path)
    logger.info("Explaining %d slides from %s", len(slides), pptx_path.name)

    client = GeminiClient()
    results = await asyncio.gather(
        *(_explain_slide(client, number, text) for number, text in slides)
    )

    _save_json(list(results), output_path)
    logger.info("Saved explanations to %s", output_path)
    return output_path


async def _explain_slide(client: GeminiClient, slide_number: int, slide_text: str) -> dict:
    """Explain one slide, returning its result or its error message."""
    try:
        explanation = await client.explain(build_prompt(slide_number, slide_text))
        return {"slide": slide_number, "explanation": explanation.strip(), "error": None}
    except Exception as error:
        message = str(error) or type(error).__name__
        logger.error("Slide %d failed: %s", slide_number, message)
        return {"slide": slide_number, "explanation": None, "error": message}


def _save_json(results: list[dict], output_path: Path) -> None:
    """Write the results to a JSON file, creating its folder if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
