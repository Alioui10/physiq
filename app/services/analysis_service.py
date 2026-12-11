import json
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
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT + language_instruction(language)},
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
    data = json.loads(raw)
    data["disclaimer"] = (
        "AI estimates are not a substitute for professional body composition measurements."
    )
    return BodyAnalysisResult(**data)
