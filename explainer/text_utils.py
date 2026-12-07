import re


def clean_text(raw: str) -> str:
    text = raw.replace("\x0b", "\n").replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text).strip()
    return text