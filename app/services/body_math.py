"""Body-fat formulas and their combination with the visual estimate.

The photo alone is a weak signal, so it is combined with a formula that only needs
the user's measurements:
- RFM (Woolcott & Bergman, 2018): height and waist, validated against DXA scans.
- Deurenberg (1991): BMI, age and sex. It over-estimates muscular people.
The blending weights are reasoned defaults: tune them with scripts/evaluate.py.
"""
from dataclasses import dataclass
from typing import Literal, Optional

Sex = Literal["male", "female"]
Confidence = Literal["low", "medium", "high"]

_LIMITS = {"male": (4.0, 55.0), "female": (11.0, 60.0)}
_CATEGORIES = {
    "male": ((6, "Essential Fat"), (14, "Athletic"), (18, "Fitness"), (25, "Acceptable")),
    "female": ((14, "Essential Fat"), (21, "Athletic"), (25, "Fitness"), (32, "Acceptable")),
}


@dataclass(frozen=True)
class BodyStats:
    sex: Sex
    age: int
    height_cm: float
    weight_kg: float
    waist_cm: Optional[float] = None


@dataclass(frozen=True)
class BodyFatEstimate:
    value: float
    low: float
    high: float
    confidence: Confidence


def relative_fat_mass(stats: BodyStats) -> Optional[float]:
    if not stats.waist_cm:
        return None
    return 64 - 20 * stats.height_cm / stats.waist_cm + (12 if stats.sex == "female" else 0)


def bmi_body_fat(stats: BodyStats) -> float:
    bmi = stats.weight_kg / (stats.height_cm / 100) ** 2
    return 1.20 * bmi + 0.23 * stats.age - (10.8 if stats.sex == "male" else 0) - 5.4


def category(body_fat: float, sex: Sex) -> str:
    return next((name for limit, name in _CATEGORIES[sex] if body_fat < limit), "Obese")


def combine(visual: float, visual_confidence: Confidence, muscular: bool, stats: BodyStats) -> BodyFatEstimate:
    """Weighted average of the photo and the formula, with an honest error range."""
    rfm = relative_fat_mass(stats)
    if rfm is not None:
        formula, formula_weight, margin = rfm, 0.5, 3.0
    else:
        # BMI cannot tell muscle from fat: nearly ignore it for muscular people.
        formula, formula_weight, margin = bmi_body_fat(stats), 0.1 if muscular else 0.3, 4.0
    if visual_confidence == "low":
        formula_weight = min(formula_weight + 0.25, 0.75)
        margin += 1.5

    low_limit, high_limit = _LIMITS[stats.sex]
    clamp = lambda x: min(max(x, low_limit), high_limit)
    formula = clamp(formula)
    value = clamp(visual * (1 - formula_weight) + formula * formula_weight)

    gap = abs(visual - formula)
    disagree = gap > 8 and not (muscular and rfm is None)
    if disagree:
        margin += 1.5
    if disagree or visual_confidence == "low":
        confidence: Confidence = "low"
    elif rfm is not None and visual_confidence == "high" and gap <= 4:
        confidence = "high"
    else:
        confidence = "medium"
    return BodyFatEstimate(round(value, 1), round(clamp(value - margin)), round(clamp(value + margin)), confidence)
