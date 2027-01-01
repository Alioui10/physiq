from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional


class BodyAnalysisResult(BaseModel):
    body_fat_pct: float = Field(..., description="Estimated body fat percentage")
    body_fat_low: Optional[float] = Field(None, description="Low end of the likely range")
    body_fat_high: Optional[float] = Field(None, description="High end of the likely range")
    body_fat_category: str = Field(..., description="e.g. 'Athletic', 'Fitness', 'Acceptable', 'Obese'")
    lean_mass_pct: float
    estimated_body_type: str = Field(..., description="Ectomorph / Mesomorph / Endomorph")
    visible_muscle_groups: list[str]
    key_observations: list[str]
    recommendations: list[str]
    confidence: str = Field(..., description="low / medium / high")
    disclaimer: str = "AI estimates are not a substitute for professional body composition measurements."


class Exercise(BaseModel):
    name: str
    sets: int
    reps: str = Field(..., description="e.g. '8-10' or 'AMRAP'")
    rest_seconds: int
    notes: Optional[str] = None


class WorkoutDay(BaseModel):
    day_label: str = Field(..., description="e.g. 'Day 1 – Push'")
    muscle_focus: list[str]
    exercises: list[Exercise]
    estimated_duration_min: int


class NutritionPlan(BaseModel):
    daily_calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    meal_timing_tips: list[str]
    foods_to_prioritize: list[str]
    foods_to_limit: list[str]


class WeeklyProgram(BaseModel):
    program_name: str
    goal: str
    duration_weeks: int
    workout_days: list[WorkoutDay]
    rest_day_activities: list[str]
    nutrition: NutritionPlan
    progression_notes: str
    important_notes: list[str]


class ChatResponse(BaseModel):
    reply: str
    suggested_follow_ups: list[str] = Field(default_factory=list)


class ErrorDetail(BaseModel):
    detail: str
    code: Optional[str] = None
