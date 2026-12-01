import re
import unicodedata


def clean_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text)
    without_formatting = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", normalized)
    return re.sub(r"\s+", " ", without_formatting).strip()


def build_text(ingredients: str, instructions: str) -> str:
    return f"Bahan: {clean_text(ingredients)} Instruksi: {clean_text(instructions)}"
