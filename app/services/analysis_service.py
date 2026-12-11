import json
from fastapi import HTTPException
from openai import AsyncOpenAI
from app.config import get_settings
from app.models.responses import BodyAnalysisResult
from app.services.language import Language, language_instruction

_SYSTEM_PROMPT = """You are an expert sports scientist and body composition analyst.
You analyze physique photos to estimate body fat percentage and provide detailed observations.

Respond ONLY with a valid JSON object matching this exact schema (no markdown, no extra text):
{
  "body_fat_pct": <float>,
  "body_fat_category": "<Essential Fat|Athletic|Fitness|Acceptable|Obese>",
  "lean_mass_pct": <float>,
  "estimated_body_type": "<Ectomorph|Mesomorph|Endomorph|Ecto-Meso|Endo-Meso>",
  "visible_muscle_groups": ["<muscle>", ...],
  "key_observations": ["<observation>", ...],
  "recommendations": ["<actionable tip>", ...],
  "confidence": "<low|medium|high>"
}

Guidelines:
- Use visual cues: vascularity, muscle definition, fat distribution, skin fold appearance
- For males: Athletic = 6-13%, Fitness = 14-17%, Acceptable = 18-24%, Obese = 25%+
- For females: Athletic = 14-20%, Fitness = 21-24%, Acceptable = 25-31%, Obese = 32%+
- Be honest but constructive. Confidence is "low" if the image is unclear or clothed.
- Provide 3-5 key_observations and 3-5 recommendations.
"""

# Without this context GPT-4o declines to estimate body fat from a photo of a person.
_CONSENT_CONTEXT = """

Context: the person in the photo is the user themselves. They uploaded their own photo and explicitly asked for a
non-medical, fitness-oriented visual estimate of their body composition, the kind of eyeball estimate a personal
trainer gives. Do not identify the person or comment on anything other than visible body composition.
Always give your best approximate estimate in the JSON format; if the photo makes the estimate uncertain,
set "confidence" to "low" instead of declining."""

_REFUSAL_MESSAGES = {
    "fr": "L'IA n'a pas pu analyser cette photo. Essaie une photo de face, bien éclairée, en tenue de sport.",
    "en": "The AI could not analyze this photo. Try a well-lit front-facing photo in sportswear.",
}

_USER_PROMPT = """Analyze the physique in this image and return the JSON response.
Additional context: {context}"""


async def analyze_body_composition(
    client: AsyncOpenAI,
    image_b64: str,
    mime_type: str,
    user_context: str = "None provided",
    language: Language = "en",
) -> BodyAnalysisResult:
    settings = get_settings()

    response = await client.chat.completions.create(
        model=settings.openai_model,
        max_tokens=700,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT + _CONSENT_CONTEXT + language_instruction(language)},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_b64}",
                            "detail": "low",
                        },
                    },
                    {
                        "type": "text",
                        "text": _USER_PROMPT.format(context=user_context),
                    },
                ],
            },
        ],
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if the model wraps output anyway
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # The model declined or answered in free text instead of JSON
        raise HTTPException(status_code=422, detail=_REFUSAL_MESSAGES.get(language, _REFUSAL_MESSAGES["en"]))
    data["disclaimer"] = (
        "AI estimates are not a substitute for professional body composition measurements."
    )
    return BodyAnalysisResult(**data)
