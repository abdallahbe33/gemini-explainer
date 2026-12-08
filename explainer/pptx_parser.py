"""Extraction of slide text from PowerPoint (.pptx) files."""

from pathlib import Path

from pptx import Presentation

from explainer.text_utils import clean_text


def extract_slides(pptx_path: Path) -> list[tuple[int, str]]:
    """Return (slide_number, text) for every slide that has text.

    Empty slides are skipped but keep their original numbering (e.g. 1, 2, 4).
    """
    presentation = Presentation(str(pptx_path))
    slides = []
    for slide_number, slide in enumerate(presentation.slides, start=1):
        slide_text = clean_text("\n".join(_shape_texts(slide)))
        if slide_text:
            slides.append((slide_number, slide_text))
    return slides


def _shape_texts(slide) -> list[str]:
    """Return the text of every text box on a slide."""
    return [shape.text_frame.text for shape in slide.shapes if shape.has_text_frame]
