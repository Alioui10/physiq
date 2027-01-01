from typing import Optional
from fastapi import APIRouter, Cookie, Depends
from openai import AsyncOpenAI
from app.config import get_settings
from app.routers.access import spend
from app.services.openai_client import get_openai_client
from app.services.chat_service import chat_with_coach
from app.services.demo_data import fake_chat
from app.models.requests import ChatRequest
from app.models.responses import ChatResponse

router = APIRouter(prefix="/chat", tags=["Coach Chat"])


@router.post("", response_model=ChatResponse)
async def coach_chat(
    req: ChatRequest,
    client: AsyncOpenAI = Depends(get_openai_client),
    physiq_session: Optional[str] = Cookie(default=None),
) -> ChatResponse:
    settings = get_settings()
    async with spend(physiq_session, "chats"):
        if settings.demo_mode:
            last = req.messages[-1].content
            return ChatResponse(**(await fake_chat(last, req.language)))
        return await chat_with_coach(client, req)
