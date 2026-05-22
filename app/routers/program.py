from fastapi import APIRouter, Depends
from openai import AsyncOpenAI
from app.config import get_settings
from app.services.openai_client import get_openai_client
from app.services.program_service import generate_program
from app.services.demo_data import fake_program
from app.models.requests import ProgramRequest
from app.models.responses import WeeklyProgram

router = APIRouter(prefix="/program", tags=["Program Generation"])


@router.post("/generate", response_model=WeeklyProgram)
async def create_program(
    req: ProgramRequest,
    client: AsyncOpenAI = Depends(get_openai_client),
) -> WeeklyProgram:
    settings = get_settings()
    if settings.demo_mode:
        return WeeklyProgram(**(await fake_program(req)))
    return await generate_program(client, req)
