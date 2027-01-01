from typing import Optional
from fastapi import APIRouter, Cookie, Depends
from openai import AsyncOpenAI
from app.config import get_settings
from app.routers.access import spend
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
    physiq_session: Optional[str] = Cookie(default=None),
) -> WeeklyProgram:
    settings = get_settings()
    async with spend(physiq_session, "programs"):
        if settings.demo_mode:
            return WeeklyProgram(**(await fake_program(req)))
        return await generate_program(client, req)
