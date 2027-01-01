import json

from fastapi import HTTPException
from pydantic import BaseModel, Field, ValidationError

from app.models.responses import BodyAnalysisResult
from app.services.body_math import BodyStats, Confidence, category, combine
from app.services.language import Language, language_instruction
from app.services.vision_client import complete_json

_SYSTEM_PROMPT = """You are an experienced body composition coach. You estimate body fat percentage from a photo.

Context: the adult in the photo uploaded their own picture and asked for a non-medical, fitness-oriented visual
estimate. Never identify the person, never comment on anything but visible body composition.

Work in this order:
1. Check the photo. "body_visible" is true only if a real human torso is visible well enough to judge body fat
   (bare or in tight clothes). Objects, landscapes, blank images, faces only, drawings → false.
   "looks_adult" is false if the person could be under 18.
2. Describe what you SEE, before any number: abs, obliques, lower belly, love handles, waist versus hips and chest,
   chest, arms, vascularity, skin folds.
3. Match these cues to the scale of the person's sex, and give the range, then the best value.
   Use the whole scale. Do not fall back on a "typical" value: if the belly is round, say so and go high;
   if the abs are deeply cut, go low.

Scale for men:
- 5-8: striations, veins on the abs, every ab deeply separated
- 9-12: full six-pack visible at rest, visible obliques, very little lower-belly fat
- 13-16: upper abs visible, lower abs blurred, flat waist
- 17-20: flat or nearly flat belly, abs barely suggested, soft lower belly
- 21-25: no abs, soft belly, love handles, rounder waist
- 26-30: clearly round belly, chest softening, waist as wide as the hips
- 31-36: belly protrudes, fat on chest and back, skin folds at the waist
- 37+: large hanging belly, little visible body structure
Scale for women:
- 13-17: abs clearly visible, very little fat on hips
- 18-22: some ab definition, slim hips and thighs
- 23-27: flat belly without definition, soft curves
- 28-32: soft belly, fuller hips and thighs
- 33-38: round belly, marked fat on hips, thighs and arms
- 39+: belly protrudes, skin folds at the waist

Lighting, a post-workout pump, wet skin or flexing make people look 1-3 points leaner: take it into account only
if you actually see these conditions. Muscle size is not fat: a broad, muscular person can be lean.

Answer ONLY with this JSON object:
{
  "body_visible": <bool>,
  "looks_adult": <bool>,
  "visual_cues": "<short description of step 2>",
  "range_low": <number>,
  "range_high": <number>,
  "body_fat_pct": <number>,
  "photo_confidence": "<low|medium|high>",
  "muscular": <bool, clearly more muscle than an untrained person>,
  "estimated_body_type": "<Ectomorph|Mesomorph|Endomorph|Ecto-Meso|Endo-Meso>",
  "visible_muscle_groups": ["<muscle>", ...],
  "key_observations": ["<3 to 5 observations, no percentage>"],
  "recommendations": ["<3 to 5 actionable tips>"]
}
"photo_confidence" is "low" if the belly is hidden, clothed, blurred or badly lit.
Be kind and constructive, never judgmental. Never write a body fat percentage in the texts."""

_ERRORS = {
    "no_body": {
        "fr": "Je ne vois pas assez ton corps sur cette photo. Prends-toi de face, ventre visible, avec une bonne lumière. Ton essai n'est pas décompté.",
        "en": "I can't see your body well enough in this photo. Face the camera, belly visible, in good light. Your free try was not used.",
    },
    "minor": {
        "fr": "Physiq est réservé aux adultes (18 ans et plus). Je ne peux pas analyser cette photo.",
        "en": "Physiq is for adults only (18+). I can't analyze this photo.",
    },
    "refused": {
        "fr": "L'IA n'a pas pu analyser cette photo. Essaie une photo de face, bien éclairée, en tenue de sport. Ton essai n'est pas décompté.",
        "en": "The AI could not analyze this photo. Try a well-lit front-facing photo in sportswear. Your free try was not used.",
    },
    "unavailable": {
        "fr": "Il y a trop de monde en ce moment. Réessaie dans quelques minutes, ton essai n'est pas décompté.",
        "en": "Too many people right now. Try again in a few minutes, your free try was not used.",
    },
}


class VisualReading(BaseModel):
    """What the vision model reads on the photo."""
    body_visible: bool
    looks_adult: bool
    body_fat_pct: float = Field(0, ge=0, le=70)
    photo_confidence: Confidence = "low"
    muscular: bool = False
    estimated_body_type: str = "Mesomorph"
    visible_muscle_groups: list[str] = Field(default_factory=list)
    key_observations: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


def _error(key: str, language: Language, status: int = 422) -> HTTPException:
    return HTTPException(status_code=status, detail=_ERRORS[key][language])


async def read_photo(image_b64: str, mime_type: str, stats: BodyStats, language: Language) -> VisualReading:
    """Visual estimate only. Weight and height are left out on purpose, so that the photo
    and the formula stay two independent opinions."""
    sex = "man" if stats.sex == "male" else "woman"
    messages = [
        {"role": "system", "content": _SYSTEM_PROMPT + language_instruction(language)},
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{image_b64}", "detail": "high"}},
                {"type": "text", "text": f"Adult {sex}, {stats.age} years old. Analyze this photo."},
            ],
        },
    ]
    try:
        raw = await complete_json(messages, max_tokens=700)
    except HTTPException:
        raise _error("unavailable", language, 503)
    try:
        # Keep only the JSON object, even if the model wraps it in text or a code fence
        reading = VisualReading(**json.loads(raw[raw.index("{"): raw.rindex("}") + 1]))
    except (ValueError, ValidationError):
        raise _error("refused", language)
    if not reading.body_visible:
        raise _error("no_body", language)
    if not reading.looks_adult:
        raise _error("minor", language)
    if reading.body_fat_pct < 3:
        raise _error("refused", language)
    return reading


async def analyze_body_composition(
    image_b64: str, mime_type: str, stats: BodyStats, language: Language = "en"
) -> BodyAnalysisResult:
    reading = await read_photo(image_b64, mime_type, stats, language)
    estimate = combine(reading.body_fat_pct, reading.photo_confidence, reading.muscular, stats)
    return BodyAnalysisResult(
        body_fat_pct=estimate.value,
        body_fat_low=estimate.low,
        body_fat_high=estimate.high,
        body_fat_category=category(estimate.value, stats.sex),
        lean_mass_pct=round(100 - estimate.value, 1),
        estimated_body_type=reading.estimated_body_type,
        visible_muscle_groups=reading.visible_muscle_groups,
        key_observations=reading.key_observations,
        recommendations=reading.recommendations,
        confidence=estimate.confidence,
    )
