from typing import Literal, Optional

from fastapi import APIRouter, Cookie, Depends, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.config import Settings, get_settings
from app.models.responses import BodyAnalysisResult
from app.routers.access import spend
from app.services import access_store
from app.services.analysis_service import analyze_body_composition
from app.services.body_math import BodyStats
from app.services.demo_data import fake_analysis
from app.utils.image import validate_and_encode_image

router = APIRouter(prefix="/analysis", tags=["Body Analysis"])


@router.post("/upload", response_model=BodyAnalysisResult)
async def upload_and_analyze(
    photo: UploadFile = File(...),
    sex: Literal["male", "female"] = Form(...),
    age: int = Form(..., ge=18, le=100),
    height_cm: float = Form(..., ge=120, le=230),
    weight_kg: float = Form(..., ge=35, le=300),
    waist_cm: Optional[float] = Form(default=None, ge=45, le=220),
    language: Literal["fr", "en"] = Form(default="en"),
    physiq_session: Optional[str] = Cookie(default=None),
    settings: Settings = Depends(get_settings),
) -> BodyAnalysisResult:
    stats = BodyStats(sex=sex, age=age, height_cm=height_cm, weight_kg=weight_kg, waist_cm=waist_cm)
    async with spend(physiq_session, "analyses"):
        image_b64, mime_type = await validate_and_encode_image(photo, settings.max_image_bytes)
        if settings.demo_mode:
            context = f"{sex}, {age} years old, {height_cm:g} cm, {weight_kg:g} kg"
            return BodyAnalysisResult(**(await fake_analysis(context, language)))
        if not await run_in_threadpool(access_store.take_daily_slot):
            raise HTTPException(status_code=503, detail="daily_limit")
        return await analyze_body_composition(image_b64, mime_type, stats, language)
