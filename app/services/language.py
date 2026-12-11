from typing import Literal

Language = Literal["fr", "en"]

_LANGUAGE_NAMES = {"fr": "French", "en": "English"}


def language_instruction(language: Language, json_output: bool = True) -> str:
    """Instruction appended to system prompts so GPT-4o answers in the user's language."""
    name = _LANGUAGE_NAMES.get(language, "English")
    text = f"\n\nLanguage: write every human-readable text of your answer in {name}."
    if json_output:
        text += (
            " Keep the JSON keys exactly as specified, and keep fixed enum values"
            " (body_fat_category, estimated_body_type, confidence) in English as listed in the schema."
        )
    return text
