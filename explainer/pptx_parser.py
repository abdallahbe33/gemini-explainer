from pptx import Presentation
from pathlib import Path
from explainer.text_utils import clean_text

def extract_slides(pptx_path: Path) -> list[tuple[int, str]]:
    presentation = Presentation(str(pptx_path))
    slides = []
    for slide_number, slide in enumerate(presentation.slides, start=1):
        slide_text = ""
        for shape in slide.shapes:
            if shape.has_text_frame:
                slide_text += shape.text_frame.text + " "
        slides.append((slide_number, clean_text(slide_text)))
    return slides