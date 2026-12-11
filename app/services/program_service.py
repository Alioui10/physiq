import json
from openai import AsyncOpenAI
from app.config import get_settings
from app.models.requests import ProgramRequest
from app.models.responses import WeeklyProgram
from app.services.language import language_instruction

_SYSTEM_PROMPT = """You are an elite certified personal trainer and sports nutritionist.
Generate a detailed, science-based fitness program tailored to the user's stats and goals.

Respond ONLY with a valid JSON object matching this exact schema (no markdown, no extra text):
{
  "program_name": "<string>",
  "goal": "<string>",
  "duration_weeks": <int>,
  "workout_days": [
    {
      "day_label": "<string, e.g. 'Day 1 – Push'>",
      "muscle_focus": ["<muscle>"],
      "exercises": [
        {
          "name": "<exercise name>",
          "sets": <int>,
          "reps": "<string, e.g. '8-10' or 'AMRAP'>",
          "rest_seconds": <int>,
          "notes": "<optional cue>"
        }
      ],
      "estimated_duration_min": <int>
    }
  ],
  "rest_day_activities": ["<activity>"],
  "nutrition": {
    "daily_calories": <int>,
    "protein_g": <int>,
    "carbs_g": <int>,
    "fat_g": <int>,
    "meal_timing_tips": ["<tip>"],
    "foods_to_prioritize": ["<food>"],
    "foods_to_limit": ["<food>"]
  },
  "progression_notes": "<how to progress week over week>",
  "important_notes": ["<safety or lifestyle note>"]
}

Principles:
- Calories: use Mifflin-St Jeor TDEE adjusted for goal (deficit for fat loss, surplus for muscle)
- Protein: 1.6-2.2 g/kg bodyweight
- Program split must match days_per_week and available equipment
- For beginners: full-body 2-3x/week. Intermediate: PPL or Upper/Lower. Advanced: varied splits.
- Include warm-up cues in notes where appropriate.
"""


async def generate_program(client: AsyncOpenAI, req: ProgramRequest) -> WeeklyProgram:
    settings = get_settings()

    user_message = (
        f"Age: {req.age}, Sex: {req.sex.value}, Weight: {req.weight_kg} kg, "
        f"Height: {req.height_cm} cm"
        + (f", Body fat: {req.body_fat_pct}%" if req.body_fat_pct else "")
        + f"\nGoal: {req.goal.value}, Level: {req.fitness_level.value}, "
        f"Days/week: {req.days_per_week}"
        + (f"\nEquipment: {', '.join(req.equipment)}" if req.equipment else "\nEquipment: bodyweight only")
        + (f"\nInjuries/limits: {req.injuries_or_limits}" if req.injuries_or_limits else "")
        + (f"\nNotes: {req.additional_notes}" if req.additional_notes else "")
    )

    response = await client.chat.completions.create(
        model=settings.openai_model,
        max_tokens=4096,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT + language_instruction(req.language)},
            {"role": "user", "content": user_message},
        ],
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    data = json.loads(raw)
    return WeeklyProgram(**data)
