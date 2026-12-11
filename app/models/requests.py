from __future__ import annotations
from pydantic import BaseModel, Field
from enum import Enum
from typing import Literal, Optional


class FitnessGoal(str, Enum):
    lose_fat = "lose_fat"
    build_muscle = "build_muscle"
    recomposition = "recomposition"
    maintain = "maintain"
    athletic_performance = "athletic_performance"


class FitnessLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class Sex(str, Enum):
    male = "male"
    female = "female"


class ProgramRequest(BaseModel):
    age: int = Field(..., ge=13, le=100)
    sex: Sex
    weight_kg: float = Field(..., gt=0, le=300)
    height_cm: float = Field(..., gt=0, le=280)
    body_fat_pct: Optional[float] = Field(None, ge=2, le=60)
    goal: FitnessGoal
    fitness_level: FitnessLevel
    days_per_week: int = Field(..., ge=1, le=7)
    equipment: list[str] = Field(
        default_factory=list,
        description="Available equipment e.g. ['barbell', 'dumbbells', 'pull-up bar']",
    )
    injuries_or_limits: Optional[str] = None
    additional_notes: Optional[str] = None
    language: Literal["fr", "en"] = "en"


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1)
    user_context: Optional[dict] = Field(
        None,
        description="Optional user stats/program context to ground the coach",
    )
    language: Literal["fr", "en"] = "en"
