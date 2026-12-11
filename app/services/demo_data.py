"""
Context-aware demo engine.
Parses real user input to return believable, personalised results
without calling OpenAI.
"""
import asyncio
import re
from app.models.requests import ProgramRequest, FitnessGoal, Sex
from app.services.demo_data_fr import translate_fr


# ── Context parser ─────────────────────────────────────────────────────────────

def _parse_context(context: str) -> dict:
    """Extract weight, height, age, sex from a free-text context string."""
    ctx = context.lower()

    # Weight: 100kg / 100 kg / 100KG
    wm = re.search(r'(\d+(?:\.\d+)?)\s*kg', ctx)
    weight = float(wm.group(1)) if wm else None

    # Height: 175cm / 1.75m / 1m75 / 1,75m
    height = None
    cm_m = re.search(r'(\d{3})\s*cm', ctx)
    m_dot = re.search(r'1[.,](\d{2})\s*m', ctx)
    m_sep = re.search(r'1\s*m\s*(\d{2})', ctx)
    if cm_m:
        height = float(cm_m.group(1))
    elif m_dot:
        height = 100 + float(m_dot.group(1))
    elif m_sep:
        height = 100 + float(m_sep.group(1))

    # Age
    am = re.search(r'(\d{1,2})\s*(?:years?|ans?|yo|y\.o\.?)', ctx)
    age = int(am.group(1)) if am else 28

    # Sex
    is_female = bool(re.search(r'\b(?:female|woman|femme|girl)\b', ctx))

    return {'weight': weight, 'height': height, 'age': age, 'is_female': is_female}


def _estimate_bf(weight: float, height_cm: float, age: int, is_female: bool) -> float:
    """Deurenberg BMI→BF% formula."""
    bmi = weight / (height_cm / 100) ** 2
    sex = 0 if is_female else 1
    bf = 1.20 * bmi + 0.23 * age - 10.8 * sex - 5.4
    return round(max(5.0, min(55.0, bf)), 1)


def _bf_category(bf: float, is_female: bool) -> str:
    if is_female:
        if bf < 14:   return "Essential Fat"
        if bf < 21:   return "Athletic"
        if bf < 25:   return "Fitness"
        if bf < 32:   return "Acceptable"
        return "Obese"
    else:
        if bf < 6:    return "Essential Fat"
        if bf < 14:   return "Athletic"
        if bf < 18:   return "Fitness"
        if bf < 25:   return "Acceptable"
        return "Obese"


def _body_type(bf: float, is_female: bool) -> str:
    threshold_lean   = 15 if is_female else 13
    threshold_middle = 26 if is_female else 22
    if bf < threshold_lean:   return "Mesomorph"
    if bf < threshold_middle: return "Ecto-Meso"
    return "Endomorph"


# ── Analysis demo ──────────────────────────────────────────────────────────────

def _build_analysis(bf: float, category: str, body_type: str, is_female: bool) -> dict:
    lean = round(100 - bf, 1)

    # Observation + recommendation sets tiered by body fat level
    if bf < 14:
        visible = ["Chest", "Shoulders", "Biceps", "Triceps", "Abs", "Lats", "Serratus"]
        observations = [
            "Excellent muscle definition with visible striations in shoulders and chest",
            "Abdominal vascularity present — sub-10% abdominal fat",
            "Strong shoulder-to-waist V-taper, indicating well-developed lats",
            "Upper and lower abs visible under good lighting",
            "Overall symmetry is competition-ready",
        ]
        recs = [
            "You're in elite condition — focus on performance and maintenance",
            "Keep protein at 2.2g/kg to preserve lean tissue",
            "Introduce a mini reverse diet (+100 kcal/week) if energy is dropping",
            "Prioritise recovery: 8h sleep, deload every 6th week",
            "Add loaded stretching (deep deficit lunges, cable flyes) for continued hypertrophy",
        ]
    elif bf < 20:
        visible = ["Chest", "Shoulders", "Biceps", "Upper Abs", "Lats", "Forearms"]
        observations = [
            "Clear muscle definition visible across upper body, particularly shoulders",
            "Upper abdominal outline present; lower abs covered by a thin fat layer",
            "Good v-taper with solid lat width relative to waist",
            "Arms show balanced development with moderate peak",
            "Minor fat storage around lower abdomen — typical last-resort zone",
        ]
        recs = [
            "Enter a moderate 300 kcal deficit to reveal lower abs over 8–10 weeks",
            "Maintain heavy compound lifts on the cut to preserve muscle",
            "Add 20 min low-intensity cardio 3×/week to accelerate the deficit",
            "Keep protein at 2g/kg — critical to prevent muscle loss during cut",
            "Track waist circumference weekly; better feedback than the scale",
        ]
    elif bf < 28:
        visible = ["Shoulders", "Biceps", "Upper Back", "Quads"]
        observations = [
            "Moderate muscle development visible beneath a noticeable fat layer",
            "Subcutaneous fat storage around abdomen and flanks is the primary concern",
            "Shoulders show decent development but lack definition due to fat overlay",
            "Muscle base appears solid — significant visual transformation possible with fat loss",
            "Classic 'skinnyfat' or 'bulk gone too far' physique — recomposition or cut recommended",
        ]
        recs = [
            "Start a 400–500 kcal deficit — you have enough fat reserves for an aggressive cut",
            "Prioritise compound movements (squat, deadlift, bench, row) to signal muscle retention",
            "Aim for 1.8g protein per kg of bodyweight every single day",
            "Track food with an app for at least 30 days — awareness is the first weapon",
            "Expect 0.5–1kg fat loss per week; visible abs likely 16–20 weeks away",
        ]
    else:
        visible = ["Shoulders (partially)", "Upper Arms"]
        observations = [
            "Significant fat storage across abdomen, flanks, and upper body",
            "Muscle definition not visible due to subcutaneous fat layer",
            "Carrying excess visceral and subcutaneous fat — metabolic health risk zone",
            "Posture affected — anterior pelvic tilt likely from hip flexor tightness",
            "Strong foundation underneath — transformation potential is very high",
        ]
        recs = [
            "Start with a 500 kcal daily deficit — sustainable fat loss of ~0.5kg/week",
            "Walk 8,000–10,000 steps/day before adding formal cardio — biggest return on effort",
            "Lift weights 3× per week minimum — muscle preserved = metabolism protected",
            "Eat 1.6g protein per kg bodyweight — helps satiety and muscle retention",
            "Focus on whole foods, cut liquid calories (soda, juice, alcohol) first",
        ]

    conf = "high" if (bf < 14 or bf > 28) else "medium"

    return {
        "body_fat_pct": bf,
        "body_fat_category": category,
        "lean_mass_pct": lean,
        "estimated_body_type": body_type,
        "visible_muscle_groups": visible,
        "key_observations": observations,
        "recommendations": recs,
        "confidence": conf,
        "disclaimer": "AI estimates are not a substitute for professional body composition measurements.",
    }


# ── Program demo ───────────────────────────────────────────────────────────────

def _mifflin_tdee(weight: float, height_cm: float, age: int, is_female: bool, days: int) -> int:
    """Mifflin-St Jeor BMR × activity multiplier."""
    if is_female:
        bmr = 10 * weight + 6.25 * height_cm - 5 * age - 161
    else:
        bmr = 10 * weight + 6.25 * height_cm - 5 * age + 5
    multipliers = {1: 1.2, 2: 1.375, 3: 1.375, 4: 1.465, 5: 1.55, 6: 1.65, 7: 1.725}
    return round(bmr * multipliers.get(days, 1.465))


def _goal_calories(tdee: int, goal: FitnessGoal) -> int:
    adj = {
        FitnessGoal.lose_fat: -450,
        FitnessGoal.build_muscle: +300,
        FitnessGoal.recomposition: 0,
        FitnessGoal.maintain: 0,
        FitnessGoal.athletic_performance: +200,
    }
    return tdee + adj.get(goal, 0)


_WORKOUT_LIBRARY = {
    4: [
        {
            "day_label": "Day 1 – Push",
            "muscle_focus": ["Chest", "Shoulders", "Triceps"],
            "exercises": [
                {"name": "Barbell Bench Press", "sets": 4, "reps": "6-8", "rest_seconds": 120, "notes": "Control the descent — 2 sec down"},
                {"name": "Incline Dumbbell Press", "sets": 3, "reps": "8-10", "rest_seconds": 90, "notes": "Retract scapula before pressing"},
                {"name": "Seated DB Shoulder Press", "sets": 3, "reps": "10-12", "rest_seconds": 90, "notes": None},
                {"name": "Cable Lateral Raise", "sets": 3, "reps": "15-20", "rest_seconds": 60, "notes": "Slight forward lean"},
                {"name": "Tricep Rope Pushdown", "sets": 3, "reps": "12-15", "rest_seconds": 60, "notes": "Fully extend at bottom"},
                {"name": "Overhead Tricep Extension", "sets": 2, "reps": "12-15", "rest_seconds": 60, "notes": None},
            ],
            "estimated_duration_min": 65,
        },
        {
            "day_label": "Day 2 – Pull",
            "muscle_focus": ["Back", "Biceps", "Rear Delts"],
            "exercises": [
                {"name": "Weighted Pull-Ups", "sets": 4, "reps": "5-8", "rest_seconds": 120, "notes": "Full hang at bottom, chin over bar"},
                {"name": "Barbell Bent-Over Row", "sets": 4, "reps": "8-10", "rest_seconds": 90, "notes": "Pull to lower chest"},
                {"name": "Single-Arm DB Row", "sets": 3, "reps": "10-12", "rest_seconds": 75, "notes": "Drive elbow back, not up"},
                {"name": "Face Pulls", "sets": 3, "reps": "15-20", "rest_seconds": 60, "notes": "External rotation at end"},
                {"name": "Barbell Curl", "sets": 3, "reps": "10-12", "rest_seconds": 60, "notes": None},
                {"name": "Hammer Curl", "sets": 2, "reps": "12-15", "rest_seconds": 60, "notes": "Targets brachialis"},
            ],
            "estimated_duration_min": 60,
        },
        {
            "day_label": "Day 3 – Legs",
            "muscle_focus": ["Quads", "Hamstrings", "Glutes", "Calves"],
            "exercises": [
                {"name": "Barbell Back Squat", "sets": 4, "reps": "6-8", "rest_seconds": 150, "notes": "Break parallel, brace core hard"},
                {"name": "Romanian Deadlift", "sets": 3, "reps": "8-10", "rest_seconds": 120, "notes": "Feel the hamstring stretch"},
                {"name": "Leg Press", "sets": 3, "reps": "12-15", "rest_seconds": 90, "notes": None},
                {"name": "Leg Curl (Machine)", "sets": 3, "reps": "12-15", "rest_seconds": 75, "notes": None},
                {"name": "Bulgarian Split Squat", "sets": 3, "reps": "10 each", "rest_seconds": 90, "notes": "Front shin vertical"},
                {"name": "Standing Calf Raise", "sets": 4, "reps": "15-20", "rest_seconds": 45, "notes": "Pause at top"},
            ],
            "estimated_duration_min": 70,
        },
        {
            "day_label": "Day 4 – Upper",
            "muscle_focus": ["Chest", "Back", "Arms"],
            "exercises": [
                {"name": "Incline Barbell Press", "sets": 4, "reps": "8-10", "rest_seconds": 90, "notes": None},
                {"name": "Cable Row (Close Grip)", "sets": 4, "reps": "10-12", "rest_seconds": 90, "notes": "Squeeze at peak contraction"},
                {"name": "Dumbbell Lateral Raise", "sets": 4, "reps": "15-20", "rest_seconds": 60, "notes": None},
                {"name": "EZ-Bar Curl", "sets": 3, "reps": "10-12", "rest_seconds": 60, "notes": None},
                {"name": "Skull Crushers", "sets": 3, "reps": "10-12", "rest_seconds": 60, "notes": "Lower to forehead slowly"},
                {"name": "Cable Fly (Low to High)", "sets": 3, "reps": "12-15", "rest_seconds": 60, "notes": "Targets upper chest"},
            ],
            "estimated_duration_min": 60,
        },
    ],
    3: [
        {
            "day_label": "Day 1 – Full Body A",
            "muscle_focus": ["Chest", "Back", "Legs"],
            "exercises": [
                {"name": "Barbell Back Squat", "sets": 4, "reps": "6-8", "rest_seconds": 120, "notes": "Primary strength movement"},
                {"name": "Barbell Bench Press", "sets": 4, "reps": "6-8", "rest_seconds": 120, "notes": None},
                {"name": "Barbell Row", "sets": 3, "reps": "8-10", "rest_seconds": 90, "notes": None},
                {"name": "Dumbbell Shoulder Press", "sets": 3, "reps": "10-12", "rest_seconds": 75, "notes": None},
                {"name": "Romanian Deadlift", "sets": 3, "reps": "10-12", "rest_seconds": 90, "notes": None},
                {"name": "Plank", "sets": 3, "reps": "45 sec", "rest_seconds": 45, "notes": None},
            ],
            "estimated_duration_min": 60,
        },
        {
            "day_label": "Day 2 – Full Body B",
            "muscle_focus": ["Back", "Shoulders", "Legs"],
            "exercises": [
                {"name": "Deadlift", "sets": 4, "reps": "4-6", "rest_seconds": 150, "notes": "Heaviest lift of the week"},
                {"name": "Pull-Ups", "sets": 4, "reps": "6-10", "rest_seconds": 90, "notes": "Add weight if bodyweight is easy"},
                {"name": "Dumbbell Incline Press", "sets": 3, "reps": "8-10", "rest_seconds": 90, "notes": None},
                {"name": "Leg Press", "sets": 3, "reps": "12-15", "rest_seconds": 90, "notes": None},
                {"name": "Cable Lateral Raise", "sets": 3, "reps": "15-20", "rest_seconds": 60, "notes": None},
                {"name": "Ab Wheel Rollout", "sets": 3, "reps": "8-12", "rest_seconds": 60, "notes": None},
            ],
            "estimated_duration_min": 65,
        },
        {
            "day_label": "Day 3 – Full Body C",
            "muscle_focus": ["Chest", "Arms", "Legs"],
            "exercises": [
                {"name": "Front Squat", "sets": 4, "reps": "6-8", "rest_seconds": 120, "notes": "Elbows high, upright torso"},
                {"name": "Dips (weighted)", "sets": 4, "reps": "8-10", "rest_seconds": 90, "notes": None},
                {"name": "Single-Arm DB Row", "sets": 3, "reps": "10-12", "rest_seconds": 75, "notes": None},
                {"name": "Barbell Curl", "sets": 3, "reps": "10-12", "rest_seconds": 60, "notes": None},
                {"name": "Bulgarian Split Squat", "sets": 3, "reps": "10 each", "rest_seconds": 90, "notes": None},
                {"name": "Tricep Pushdown", "sets": 3, "reps": "12-15", "rest_seconds": 60, "notes": None},
            ],
            "estimated_duration_min": 60,
        },
    ],
}


def _get_workout_days(days_per_week: int, goal: FitnessGoal) -> list:
    if days_per_week <= 3:
        return _WORKOUT_LIBRARY[3]
    return _WORKOUT_LIBRARY[4]


def build_program(req: ProgramRequest) -> dict:
    is_female = req.sex == Sex.female
    tdee = _mifflin_tdee(req.weight_kg, req.height_cm, req.age, is_female, req.days_per_week)
    calories = _goal_calories(tdee, req.goal)

    protein_g = round(req.weight_kg * 2.0)
    fat_g = round(calories * 0.25 / 9)
    carb_cals = calories - (protein_g * 4) - (fat_g * 9)
    carbs_g = round(max(50, carb_cals / 4))

    goal_labels = {
        FitnessGoal.lose_fat: "Fat Loss & Muscle Retention",
        FitnessGoal.build_muscle: "Muscle Hypertrophy",
        FitnessGoal.recomposition: "Body Recomposition",
        FitnessGoal.maintain: "Maintenance & Performance",
        FitnessGoal.athletic_performance: "Athletic Performance",
    }

    prog_names = {
        FitnessGoal.lose_fat: "Physiq Cut Protocol",
        FitnessGoal.build_muscle: "Physiq Hypertrophy Program",
        FitnessGoal.recomposition: "Physiq Recomp Blueprint",
        FitnessGoal.maintain: "Physiq Maintenance Plan",
        FitnessGoal.athletic_performance: "Physiq Performance Protocol",
    }

    is_cut = req.goal == FitnessGoal.lose_fat
    meal_tips = [
        "Eat your largest carb serving around your workout — pre and post",
        "Get 30–40g protein within 90 min post-training",
        "Spread protein across 3–5 meals — aim for 30–50g per meal",
        "Don't skip breakfast — protein at your first meal reduces cravings all day",
    ]
    if is_cut:
        meal_tips.append("Consider a 16:8 intermittent fasting window to make the deficit easier to sustain")

    return {
        "program_name": prog_names[req.goal],
        "goal": goal_labels[req.goal],
        "duration_weeks": 12,
        "workout_days": _get_workout_days(req.days_per_week, req.goal),
        "rest_day_activities": [
            "30–45 min brisk walk",
            "Light mobility / stretching session",
            "Foam rolling — focus on quads and thoracic spine",
            "Swimming at easy pace",
        ],
        "nutrition": {
            "daily_calories": calories,
            "protein_g": protein_g,
            "carbs_g": carbs_g,
            "fat_g": fat_g,
            "meal_timing_tips": meal_tips,
            "foods_to_prioritize": [
                "Chicken breast & thighs", "Salmon (2×/week for omega-3)", "Eggs & egg whites",
                "Greek yoghurt (0% fat)", "White rice & oats", "Sweet potato", "Broccoli & spinach",
            ],
            "foods_to_limit": [
                "Ultra-processed snacks", "Alcohol", "Sugary drinks",
                "Fast food", "Refined white bread",
            ],
        },
        "progression_notes": (
            "Weeks 1–4: establish baseline — add weight only when you hit the top of the rep range with clean form. "
            "Weeks 5–8: push intensity, aim for 2.5–5 kg progression on main lifts per cycle. "
            "Weeks 9–12: deload on week 11 (reduce volume 40%), then peak in week 12."
        ),
        "important_notes": [
            "Warm up with 5–10 min light cardio + 2 activation sets before each session",
            "Hydrate — aim for 3–4 L of water daily",
            "Sleep is non-negotiable: 7–9 hours per night for optimal recovery",
            f"At {req.weight_kg} kg and {req.height_cm} cm your estimated TDEE is {tdee} kcal/day",
        ],
    }


# ── Chat replies ───────────────────────────────────────────────────────────────

_CHAT_BANK = {
    "fat_loss": {
        "reply": (
            "To drop body fat while keeping muscle, you need three things locked in:\n\n"
            "1️⃣ Calorie deficit — 300–400 kcal below maintenance. Aggressive cuts kill muscle.\n"
            "2️⃣ High protein — hit 2g per kg of bodyweight every single day. Non-negotiable.\n"
            "3️⃣ Keep lifting heavy — your body only holds muscle it thinks it needs. Signal demand.\n\n"
            "Most people switch to high-rep 'toning' work on a cut. That's backwards. "
            "Keep your compounds heavy and treat cardio as a bonus, not the main event."
        ),
        "suggested_follow_ups": [
            "How much cardio should I add on a cut?",
            "What's the best diet for fat loss?",
            "How do I calculate my calories?",
        ],
    },
    "chest": {
        "reply": (
            "For a bigger chest, most people are either under-stimulating it or using the wrong angles.\n\n"
            "The chest has three zones — upper (clavicular), mid (sternal), and lower. Most gym programs only "
            "hit mid with flat bench. Here's what actually works:\n\n"
            "• Incline press (30–45°) — treat it as your primary chest movement, 2×/week\n"
            "• Cable flyes low-to-high — constant tension through the full stretch\n"
            "• Loaded stretch — dumbbell flyes at the bottom position trigger more hypertrophy than the press itself\n\n"
            "Volume-wise: 12–20 sets per week for chest is the sweet spot."
        ),
        "suggested_follow_ups": [
            "How do I fix muscle imbalances?",
            "Should I train chest twice a week?",
            "What's the best supplement for muscle growth?",
        ],
    },
    "protein": {
        "reply": (
            "Protein timing matters — but not as much as total daily protein.\n\n"
            "Hierarchy:\n"
            "1. Hit your daily target — 1.8–2.2g per kg of bodyweight\n"
            "2. Spread it across 3–4 meals — your body caps muscle protein synthesis at ~40–50g per sitting\n"
            "3. Get 30–50g within 2 hours post-workout — the anabolic window is real, just wider than the '30-minute myth'\n\n"
            "Before bed: 30–40g of casein (cottage cheese or slow-digesting protein) reduces overnight muscle breakdown by up to 22%. Seriously underrated."
        ),
        "suggested_follow_ups": [
            "Is creatine worth taking?",
            "What should I eat before a workout?",
            "How do I hit my protein on a budget?",
        ],
    },
    "default": {
        "reply": (
            "Great question. The foundation of any physique transformation comes down to three things:\n\n"
            "1. Progressive overload — lift more over time. Your body adapts to stress.\n"
            "2. Protein intake — 1.8–2.2g per kg of bodyweight, every day.\n"
            "3. Calorie control — surplus to grow, deficit to cut. Simple math.\n\n"
            "Everything else — supplements, training splits, timing — is 10% of the result. "
            "Nail the fundamentals for 90 days and the transformation will speak for itself."
        ),
        "suggested_follow_ups": [
            "How do I build muscle faster?",
            "What's the best training split?",
            "How important is sleep for gains?",
        ],
    },
}


# ── Public async API ───────────────────────────────────────────────────────────

def _localize(result: dict, language: str) -> dict:
    return translate_fr(result) if language == "fr" else result


def _analysis_result(context: str) -> dict:
    parsed = _parse_context(context)
    if parsed and parsed['weight'] and parsed['height']:
        bf = _estimate_bf(parsed['weight'], parsed['height'], parsed['age'], parsed['is_female'])
        category = _bf_category(bf, parsed['is_female'])
        body_type = _body_type(bf, parsed['is_female'])
        return _build_analysis(bf, category, body_type, parsed['is_female'])
    # fallback — athletic male if no context given
    return _build_analysis(11.5, "Athletic", "Mesomorph", False)


def _chat_result(last_message: str) -> dict:
    kw = last_message.lower()
    if any(w in kw for w in ["chest", "bench", "pec", "poitrine"]):
        return _CHAT_BANK["chest"]
    if any(w in kw for w in ["protein", "eat", "meal", "diet", "nutrition", "food",
                             "manger", "protéine", "repas", "alimentation"]):
        return _CHAT_BANK["protein"]
    if any(w in kw for w in ["fat", "lose", "cut", "weight", "slim",
                             "maigrir", "poids", "gras", "perdre", "sèche"]):
        return _CHAT_BANK["fat_loss"]
    return _CHAT_BANK["default"]


async def fake_analysis(context: str = "", language: str = "en") -> dict:
    await asyncio.sleep(2.2)
    return _localize(_analysis_result(context), language)


async def fake_program(req: ProgramRequest) -> dict:
    await asyncio.sleep(2.6)
    return _localize(build_program(req), req.language)


async def fake_chat(last_message: str, language: str = "en") -> dict:
    await asyncio.sleep(1.5)
    return _localize(_chat_result(last_message), language)
