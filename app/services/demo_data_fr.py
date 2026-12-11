"""
French translations for the demo engine (demo_data.py).

The demo logic stays in English; `translate_fr` maps every known English
string of a demo result to French. Fixed enum values (body_fat_category,
estimated_body_type, confidence) are left in English: the frontend translates them.
"""
import re
from typing import Any, Callable

_FR: dict[str, str] = {
    # ── Analysis: muscle groups ──
    "Chest": "Pectoraux",
    "Shoulders": "Épaules",
    "Biceps": "Biceps",
    "Triceps": "Triceps",
    "Abs": "Abdominaux",
    "Lats": "Grands dorsaux",
    "Serratus": "Dentelés",
    "Upper Abs": "Abdominaux supérieurs",
    "Forearms": "Avant-bras",
    "Upper Back": "Haut du dos",
    "Quads": "Quadriceps",
    "Shoulders (partially)": "Épaules (en partie)",
    "Upper Arms": "Bras",
    "Back": "Dos",
    "Rear Delts": "Deltoïdes postérieurs",
    "Hamstrings": "Ischio-jambiers",
    "Glutes": "Fessiers",
    "Calves": "Mollets",
    "Arms": "Bras",
    "Legs": "Jambes",

    # ── Analysis: observations & recommendations ──
    "Excellent muscle definition with visible striations in shoulders and chest":
        "Excellente définition musculaire, avec des stries visibles sur les épaules et les pectoraux",
    "Abdominal vascularity present — sub-10% abdominal fat":
        "Vascularisation abdominale visible — moins de 10 % de graisse abdominale",
    "Strong shoulder-to-waist V-taper, indicating well-developed lats":
        "Silhouette en V marquée entre épaules et taille, signe de grands dorsaux bien développés",
    "Upper and lower abs visible under good lighting":
        "Abdominaux supérieurs et inférieurs visibles sous un bon éclairage",
    "Overall symmetry is competition-ready":
        "Symétrie générale digne d'une compétition",
    "You're in elite condition — focus on performance and maintenance":
        "Tu es en condition d'élite — concentre-toi sur la performance et le maintien",
    "Keep protein at 2.2g/kg to preserve lean tissue":
        "Garde tes protéines à 2,2 g/kg pour préserver ta masse maigre",
    "Introduce a mini reverse diet (+100 kcal/week) if energy is dropping":
        "Fais une petite reverse diet (+100 kcal/semaine) si ton énergie baisse",
    "Prioritise recovery: 8h sleep, deload every 6th week":
        "Priorité à la récupération : 8 h de sommeil, semaine de décharge toutes les 6 semaines",
    "Add loaded stretching (deep deficit lunges, cable flyes) for continued hypertrophy":
        "Ajoute des étirements en charge (fentes en déficit, écartés à la poulie) pour continuer à progresser",
    "Clear muscle definition visible across upper body, particularly shoulders":
        "Définition musculaire nette sur le haut du corps, surtout les épaules",
    "Upper abdominal outline present; lower abs covered by a thin fat layer":
        "Contour des abdominaux supérieurs visible ; abdominaux inférieurs sous une fine couche de graisse",
    "Good v-taper with solid lat width relative to waist":
        "Bon V, avec des dorsaux larges par rapport à la taille",
    "Arms show balanced development with moderate peak":
        "Bras développés de façon équilibrée, avec un pic modéré",
    "Minor fat storage around lower abdomen — typical last-resort zone":
        "Légère réserve de graisse sur le bas du ventre — la dernière zone à partir, en général",
    "Enter a moderate 300 kcal deficit to reveal lower abs over 8–10 weeks":
        "Passe en déficit modéré de 300 kcal pour faire ressortir le bas des abdos en 8 à 10 semaines",
    "Maintain heavy compound lifts on the cut to preserve muscle":
        "Garde des exercices polyarticulaires lourds pendant la sèche pour préserver le muscle",
    "Add 20 min low-intensity cardio 3×/week to accelerate the deficit":
        "Ajoute 20 min de cardio à faible intensité 3 fois par semaine pour accentuer le déficit",
    "Keep protein at 2g/kg — critical to prevent muscle loss during cut":
        "Garde tes protéines à 2 g/kg — indispensable pour ne pas perdre de muscle en sèche",
    "Track waist circumference weekly; better feedback than the scale":
        "Mesure ton tour de taille chaque semaine : plus parlant que la balance",
    "Moderate muscle development visible beneath a noticeable fat layer":
        "Développement musculaire modéré, visible sous une couche de graisse marquée",
    "Subcutaneous fat storage around abdomen and flanks is the primary concern":
        "La graisse sous-cutanée sur le ventre et les flancs est le point principal à travailler",
    "Shoulders show decent development but lack definition due to fat overlay":
        "Épaules correctement développées mais peu définies à cause de la graisse",
    "Muscle base appears solid — significant visual transformation possible with fat loss":
        "Base musculaire solide — une perte de gras changerait nettement ton physique",
    "Classic 'skinnyfat' or 'bulk gone too far' physique — recomposition or cut recommended":
        "Physique typique « skinny fat » ou « prise de masse trop poussée » — recomposition ou sèche conseillée",
    "Start a 400–500 kcal deficit — you have enough fat reserves for an aggressive cut":
        "Démarre un déficit de 400 à 500 kcal — tes réserves permettent une sèche soutenue",
    "Prioritise compound movements (squat, deadlift, bench, row) to signal muscle retention":
        "Privilégie les polyarticulaires (squat, soulevé de terre, développé couché, rowing) pour garder ton muscle",
    "Aim for 1.8g protein per kg of bodyweight every single day":
        "Vise 1,8 g de protéines par kg de poids de corps, tous les jours",
    "Track food with an app for at least 30 days — awareness is the first weapon":
        "Note ce que tu manges dans une appli pendant au moins 30 jours — en prendre conscience est la première arme",
    "Expect 0.5–1kg fat loss per week; visible abs likely 16–20 weeks away":
        "Compte 0,5 à 1 kg de gras en moins par semaine ; abdos visibles probablement dans 16 à 20 semaines",
    "Significant fat storage across abdomen, flanks, and upper body":
        "Réserves de graisse importantes sur le ventre, les flancs et le haut du corps",
    "Muscle definition not visible due to subcutaneous fat layer":
        "Définition musculaire masquée par la graisse sous-cutanée",
    "Carrying excess visceral and subcutaneous fat — metabolic health risk zone":
        "Excès de graisse viscérale et sous-cutanée — zone à risque pour la santé métabolique",
    "Posture affected — anterior pelvic tilt likely from hip flexor tightness":
        "Posture modifiée — antéversion du bassin probable, due à des fléchisseurs de hanche raides",
    "Strong foundation underneath — transformation potential is very high":
        "Bonne base en dessous — le potentiel de transformation est très élevé",
    "Start with a 500 kcal daily deficit — sustainable fat loss of ~0.5kg/week":
        "Commence par un déficit de 500 kcal par jour — environ 0,5 kg de gras en moins par semaine, durablement",
    "Walk 8,000–10,000 steps/day before adding formal cardio — biggest return on effort":
        "Marche 8 000 à 10 000 pas par jour avant d'ajouter du cardio — le meilleur rapport effort/résultat",
    "Lift weights 3× per week minimum — muscle preserved = metabolism protected":
        "Fais de la musculation au moins 3 fois par semaine — muscle préservé = métabolisme protégé",
    "Eat 1.6g protein per kg bodyweight — helps satiety and muscle retention":
        "Mange 1,6 g de protéines par kg de poids de corps — pour la satiété et le maintien du muscle",
    "Focus on whole foods, cut liquid calories (soda, juice, alcohol) first":
        "Mise sur les aliments bruts et supprime d'abord les calories liquides (sodas, jus, alcool)",
    "AI estimates are not a substitute for professional body composition measurements.":
        "Les estimations de l'IA ne remplacent pas une mesure professionnelle de la composition corporelle.",

    # ── Program: names & goals ──
    "Fat Loss & Muscle Retention": "Perte de gras et maintien musculaire",
    "Muscle Hypertrophy": "Hypertrophie musculaire",
    "Body Recomposition": "Recomposition corporelle",
    "Maintenance & Performance": "Maintien et performance",
    "Athletic Performance": "Performance athlétique",
    "Physiq Cut Protocol": "Protocole sèche Physiq",
    "Physiq Hypertrophy Program": "Programme hypertrophie Physiq",
    "Physiq Recomp Blueprint": "Plan recomposition Physiq",
    "Physiq Maintenance Plan": "Plan maintien Physiq",
    "Physiq Performance Protocol": "Protocole performance Physiq",

    # ── Program: day labels ──
    "Day 1 – Push": "Jour 1 – Poussée",
    "Day 2 – Pull": "Jour 2 – Tirage",
    "Day 3 – Legs": "Jour 3 – Jambes",
    "Day 4 – Upper": "Jour 4 – Haut du corps",
    "Day 1 – Full Body A": "Jour 1 – Full body A",
    "Day 2 – Full Body B": "Jour 2 – Full body B",
    "Day 3 – Full Body C": "Jour 3 – Full body C",

    # ── Program: exercises ──
    "Barbell Bench Press": "Développé couché à la barre",
    "Incline Dumbbell Press": "Développé incliné aux haltères",
    "Seated DB Shoulder Press": "Développé épaules assis aux haltères",
    "Cable Lateral Raise": "Élévations latérales à la poulie",
    "Tricep Rope Pushdown": "Extension triceps à la corde (poulie haute)",
    "Overhead Tricep Extension": "Extension triceps au-dessus de la tête",
    "Weighted Pull-Ups": "Tractions lestées",
    "Barbell Bent-Over Row": "Rowing barre buste penché",
    "Single-Arm DB Row": "Rowing haltère à un bras",
    "Face Pulls": "Face pulls",
    "Barbell Curl": "Curl à la barre",
    "Hammer Curl": "Curl marteau",
    "Barbell Back Squat": "Squat barre sur le dos",
    "Romanian Deadlift": "Soulevé de terre roumain",
    "Leg Press": "Presse à cuisses",
    "Leg Curl (Machine)": "Leg curl (machine)",
    "Bulgarian Split Squat": "Squat bulgare",
    "Standing Calf Raise": "Extensions mollets debout",
    "Incline Barbell Press": "Développé incliné à la barre",
    "Cable Row (Close Grip)": "Rowing poulie (prise serrée)",
    "Dumbbell Lateral Raise": "Élévations latérales aux haltères",
    "EZ-Bar Curl": "Curl à la barre EZ",
    "Skull Crushers": "Barre au front",
    "Cable Fly (Low to High)": "Écartés à la poulie (de bas en haut)",
    "Barbell Row": "Rowing barre",
    "Dumbbell Shoulder Press": "Développé épaules aux haltères",
    "Plank": "Gainage (planche)",
    "Deadlift": "Soulevé de terre",
    "Pull-Ups": "Tractions",
    "Dumbbell Incline Press": "Développé incliné aux haltères",
    "Ab Wheel Rollout": "Roue abdominale",
    "Front Squat": "Squat avant",
    "Dips (weighted)": "Dips (lestés)",
    "Tricep Pushdown": "Extension triceps à la poulie",

    # ── Program: reps & exercise notes ──
    "10 each": "10 par jambe",
    "45 sec": "45 s",
    "Control the descent — 2 sec down": "Contrôle la descente — 2 s",
    "Retract scapula before pressing": "Serre les omoplates avant de pousser",
    "Slight forward lean": "Buste légèrement penché vers l'avant",
    "Fully extend at bottom": "Tends complètement les bras en bas",
    "Full hang at bottom, chin over bar": "Bras tendus en bas, menton au-dessus de la barre",
    "Pull to lower chest": "Tire vers le bas de la poitrine",
    "Drive elbow back, not up": "Ramène le coude vers l'arrière, pas vers le haut",
    "External rotation at end": "Rotation externe en fin de mouvement",
    "Targets brachialis": "Cible le brachial",
    "Break parallel, brace core hard": "Descends sous la parallèle, gainage bien serré",
    "Feel the hamstring stretch": "Sens l'étirement des ischio-jambiers",
    "Front shin vertical": "Tibia avant vertical",
    "Pause at top": "Marque une pause en haut",
    "Squeeze at peak contraction": "Serre fort en contraction maximale",
    "Lower to forehead slowly": "Descends lentement vers le front",
    "Targets upper chest": "Cible le haut des pectoraux",
    "Primary strength movement": "Mouvement de force principal",
    "Heaviest lift of the week": "Exercice le plus lourd de la semaine",
    "Add weight if bodyweight is easy": "Ajoute du lest si c'est facile au poids du corps",
    "Elbows high, upright torso": "Coudes hauts, buste droit",

    # ── Program: rest days, nutrition & notes ──
    "30–45 min brisk walk": "30 à 45 min de marche rapide",
    "Light mobility / stretching session": "Séance légère de mobilité / étirements",
    "Foam rolling — focus on quads and thoracic spine": "Rouleau de massage — quadriceps et haut du dos",
    "Swimming at easy pace": "Natation à allure tranquille",
    "Eat your largest carb serving around your workout — pre and post":
        "Mange ta plus grosse portion de glucides autour de ta séance — avant et après",
    "Get 30–40g protein within 90 min post-training":
        "Prends 30 à 40 g de protéines dans les 90 min après l'entraînement",
    "Spread protein across 3–5 meals — aim for 30–50g per meal":
        "Répartis tes protéines sur 3 à 5 repas — vise 30 à 50 g par repas",
    "Don't skip breakfast — protein at your first meal reduces cravings all day":
        "Ne saute pas le petit-déjeuner — des protéines au premier repas limitent les fringales de la journée",
    "Consider a 16:8 intermittent fasting window to make the deficit easier to sustain":
        "Essaie le jeûne intermittent 16:8 pour tenir le déficit plus facilement",
    "Chicken breast & thighs": "Blanc et cuisses de poulet",
    "Salmon (2×/week for omega-3)": "Saumon (2 fois par semaine pour les oméga-3)",
    "Eggs & egg whites": "Œufs et blancs d'œufs",
    "Greek yoghurt (0% fat)": "Yaourt grec (0 %)",
    "White rice & oats": "Riz blanc et flocons d'avoine",
    "Sweet potato": "Patate douce",
    "Broccoli & spinach": "Brocoli et épinards",
    "Ultra-processed snacks": "Snacks ultra-transformés",
    "Alcohol": "Alcool",
    "Sugary drinks": "Boissons sucrées",
    "Fast food": "Fast-food",
    "Refined white bread": "Pain blanc raffiné",
    "Weeks 1–4: establish baseline — add weight only when you hit the top of the rep range with clean form. "
    "Weeks 5–8: push intensity, aim for 2.5–5 kg progression on main lifts per cycle. "
    "Weeks 9–12: deload on week 11 (reduce volume 40%), then peak in week 12.":
        "Semaines 1 à 4 : pose tes bases — n'ajoute du poids que lorsque tu atteins le haut de la fourchette "
        "de répétitions avec une technique propre. "
        "Semaines 5 à 8 : monte l'intensité, vise +2,5 à 5 kg par cycle sur les exercices principaux. "
        "Semaines 9 à 12 : décharge en semaine 11 (volume réduit de 40 %), puis pic de forme en semaine 12.",
    "Warm up with 5–10 min light cardio + 2 activation sets before each session":
        "Échauffe-toi avec 5 à 10 min de cardio léger et 2 séries d'activation avant chaque séance",
    "Hydrate — aim for 3–4 L of water daily": "Hydrate-toi — vise 3 à 4 L d'eau par jour",
    "Sleep is non-negotiable: 7–9 hours per night for optimal recovery":
        "Le sommeil n'est pas négociable : 7 à 9 h par nuit pour bien récupérer",

    # ── Chat: replies ──
    "To drop body fat while keeping muscle, you need three things locked in:\n\n"
    "1️⃣ Calorie deficit — 300–400 kcal below maintenance. Aggressive cuts kill muscle.\n"
    "2️⃣ High protein — hit 2g per kg of bodyweight every single day. Non-negotiable.\n"
    "3️⃣ Keep lifting heavy — your body only holds muscle it thinks it needs. Signal demand.\n\n"
    "Most people switch to high-rep 'toning' work on a cut. That's backwards. "
    "Keep your compounds heavy and treat cardio as a bonus, not the main event.":
        "Pour perdre du gras sans perdre de muscle, trois choses doivent être en place :\n\n"
        "1️⃣ Un déficit calorique — 300 à 400 kcal sous ton maintien. Une sèche trop agressive fait fondre le muscle.\n"
        "2️⃣ Beaucoup de protéines — 2 g par kg de poids de corps, tous les jours. Non négociable.\n"
        "3️⃣ Continuer à soulever lourd — ton corps ne garde que le muscle dont il pense avoir besoin. Donne-lui une raison.\n\n"
        "Beaucoup passent à des séries longues « pour se dessiner » pendant une sèche. C'est l'inverse qu'il faut faire. "
        "Garde tes polyarticulaires lourds et vois le cardio comme un bonus, pas comme l'essentiel.",
    "How much cardio should I add on a cut?": "Combien de cardio ajouter pendant une sèche ?",
    "What's the best diet for fat loss?": "Quelle est la meilleure alimentation pour perdre du gras ?",
    "How do I calculate my calories?": "Comment calculer mes calories ?",
    "For a bigger chest, most people are either under-stimulating it or using the wrong angles.\n\n"
    "The chest has three zones — upper (clavicular), mid (sternal), and lower. Most gym programs only "
    "hit mid with flat bench. Here's what actually works:\n\n"
    "• Incline press (30–45°) — treat it as your primary chest movement, 2×/week\n"
    "• Cable flyes low-to-high — constant tension through the full stretch\n"
    "• Loaded stretch — dumbbell flyes at the bottom position trigger more hypertrophy than the press itself\n\n"
    "Volume-wise: 12–20 sets per week for chest is the sweet spot.":
        "Pour développer tes pectoraux, le problème vient souvent d'un manque de stimulation ou de mauvais angles.\n\n"
        "Les pectoraux ont trois zones — haute (claviculaire), moyenne (sternale) et basse. La plupart des programmes "
        "ne travaillent que la zone moyenne avec le développé couché. Voici ce qui marche vraiment :\n\n"
        "• Développé incliné (30–45°) — fais-en ton exercice principal, 2 fois par semaine\n"
        "• Écartés à la poulie de bas en haut — tension constante sur tout l'étirement\n"
        "• Étirement en charge — les écartés aux haltères en position basse font plus progresser que le développé lui-même\n\n"
        "Côté volume : 12 à 20 séries par semaine pour les pectoraux, c'est l'idéal.",
    "How do I fix muscle imbalances?": "Comment corriger mes déséquilibres musculaires ?",
    "Should I train chest twice a week?": "Faut-il travailler les pectoraux deux fois par semaine ?",
    "What's the best supplement for muscle growth?": "Quel est le meilleur complément pour prendre du muscle ?",
    "Protein timing matters — but not as much as total daily protein.\n\n"
    "Hierarchy:\n"
    "1. Hit your daily target — 1.8–2.2g per kg of bodyweight\n"
    "2. Spread it across 3–4 meals — your body caps muscle protein synthesis at ~40–50g per sitting\n"
    "3. Get 30–50g within 2 hours post-workout — the anabolic window is real, just wider than the '30-minute myth'\n\n"
    "Before bed: 30–40g of casein (cottage cheese or slow-digesting protein) reduces overnight muscle breakdown by up to 22%. Seriously underrated.":
        "Le moment où tu prends tes protéines compte — mais moins que la quantité totale sur la journée.\n\n"
        "Par ordre d'importance :\n"
        "1. Atteins ton objectif quotidien — 1,8 à 2,2 g par kg de poids de corps\n"
        "2. Répartis-le sur 3 à 4 repas — la synthèse des protéines musculaires plafonne vers 40 à 50 g par repas\n"
        "3. Prends 30 à 50 g dans les 2 heures après l'entraînement — la fenêtre anabolique existe, elle est juste plus large que le « mythe des 30 minutes »\n\n"
        "Avant de dormir : 30 à 40 g de caséine (fromage blanc ou protéine à digestion lente) réduisent jusqu'à 22 % la dégradation musculaire nocturne. Très sous-estimé.",
    "Is creatine worth taking?": "La créatine, ça vaut le coup ?",
    "What should I eat before a workout?": "Que manger avant une séance ?",
    "How do I hit my protein on a budget?": "Comment atteindre mes protéines avec un petit budget ?",
    "Great question. The foundation of any physique transformation comes down to three things:\n\n"
    "1. Progressive overload — lift more over time. Your body adapts to stress.\n"
    "2. Protein intake — 1.8–2.2g per kg of bodyweight, every day.\n"
    "3. Calorie control — surplus to grow, deficit to cut. Simple math.\n\n"
    "Everything else — supplements, training splits, timing — is 10% of the result. "
    "Nail the fundamentals for 90 days and the transformation will speak for itself.":
        "Bonne question. Toute transformation physique repose sur trois choses :\n\n"
        "1. La surcharge progressive — soulève plus lourd au fil du temps. Ton corps s'adapte à la contrainte.\n"
        "2. Les protéines — 1,8 à 2,2 g par kg de poids de corps, tous les jours.\n"
        "3. Les calories — un surplus pour construire, un déficit pour sécher. C'est mathématique.\n\n"
        "Tout le reste — compléments, répartition des séances, timing — ne fait que 10 % du résultat. "
        "Maîtrise les bases pendant 90 jours et la transformation parlera d'elle-même.",
    "How do I build muscle faster?": "Comment prendre du muscle plus vite ?",
    "What's the best training split?": "Quelle est la meilleure répartition des séances ?",
    "How important is sleep for gains?": "Le sommeil compte-t-il vraiment pour progresser ?",
}

def _num_fr(value: str) -> str:
    """80.0 → 80, 72.5 → 72,5 (French decimal comma)."""
    return value[:-2] if value.endswith(".0") else value.replace(".", ",")


# Strings built with runtime values (see build_program in demo_data.py)
_PATTERNS: list[tuple[re.Pattern[str], Callable[[re.Match[str]], str]]] = [
    (
        re.compile(r"^At (.+) kg and (.+) cm your estimated TDEE is (\d+) kcal/day$"),
        lambda m: (
            f"Avec {_num_fr(m[1])} kg et {_num_fr(m[2])} cm, ta dépense énergétique "
            f"quotidienne estimée est de {m[3]} kcal/jour"
        ),
    ),
]

# Keys whose values are fixed enums translated by the frontend
_KEEP_KEYS = {"body_fat_category", "estimated_body_type", "confidence"}


def _translate_str(s: str) -> str:
    if s in _FR:
        return _FR[s]
    for pattern, repl in _PATTERNS:
        match = pattern.match(s)
        if match:
            return repl(match)
    return s


def translate_fr(obj: Any) -> Any:
    """Return a French copy of a demo result (dicts, lists and strings, recursively)."""
    if isinstance(obj, str):
        return _translate_str(obj)
    if isinstance(obj, list):
        return [translate_fr(v) for v in obj]
    if isinstance(obj, dict):
        return {k: (v if k in _KEEP_KEYS else translate_fr(v)) for k, v in obj.items()}
    return obj
