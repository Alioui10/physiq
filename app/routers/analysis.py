from typing import Literal
from fastapi import APIRouter, Depends, File, Form, UploadFile
from openai import AsyncOpenAI
from app.config import Settings, get_settings
from app.services.openai_client import get_openai_client
from app.services.analysis_service import analyze_body_composition
from app.services.demo_data import fake_analysis
from app.models.responses import BodyAnalysisResult
from app.utils.image import validate_and_encode_image

router = APIRouter(prefix="/analysis", tags=["Body Analysis"])


@router.post("/upload", response_model=BodyAnalysisResult)
async def upload_and_analyze(
    photo: UploadFile = File(...),
    context: str = Form(default=""),
    language: Literal["fr", "en"] = Form(default="en"),
    settings: Settings = Depends(get_settings),
    client: AsyncOpenAI = Depends(get_openai_client),
) -> BodyAnalysisResult:
    if settings.demo_mode:
        return BodyAnalysisResult(**(await fake_analysis(context, language)))
    image_b64, mime_type = await validate_and_encode_image(photo, settings.max_image_bytes)
    return await analyze_body_composition(client, image_b64, mime_type, context or "None provided", language)
