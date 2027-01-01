import re
from contextlib import asynccontextmanager
from typing import Literal, Optional

from fastapi import APIRouter, Cookie, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, field_validator

from app.config import get_settings
from app.services import access_store as store

router = APIRouter(prefix="/access", tags=["Free trial"])

COOKIE = "physiq_session"
_EMAIL = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9\-]+(\.[a-z0-9\-]+)*\.[a-z]{2,}$")
_DISPOSABLE = {
    "yopmail.com", "yopmail.fr", "mailinator.com", "guerrillamail.com", "10minutemail.com", "temp-mail.org",
    "tempmail.com", "trashmail.com", "jetable.org", "sharklasers.com", "getnada.com", "maildrop.cc", "throwawaymail.com",
}


class StartTrial(BaseModel):
    email: str = Field(..., max_length=254)
    is_adult: bool
    marketing_consent: bool = False
    language: Literal["fr", "en"] = "fr"

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    return forwarded.split(",")[0].strip() or (request.client.host if request.client else "unknown")


@router.post("/start")
async def start(body: StartTrial, request: Request, response: Response) -> dict:
    if not body.is_adult:
        raise HTTPException(status_code=422, detail="adult_required")
    if not _EMAIL.match(body.email):
        raise HTTPException(status_code=422, detail="email_invalid")
    if body.email.split("@")[1] in _DISPOSABLE:
        raise HTTPException(status_code=422, detail="email_disposable")
    try:
        token = await run_in_threadpool(
            store.start_trial, body.email, body.marketing_consent, body.language, _client_ip(request)
        )
    except store.TrialUsed:
        raise HTTPException(status_code=409, detail="trial_used")
    except store.TooManySignups:
        raise HTTPException(status_code=429, detail="too_many_signups")
    response.set_cookie(
        COOKIE, token, max_age=180 * 24 * 3600, httponly=True, samesite="lax", secure=get_settings().on_render
    )
    return {"remaining": await run_in_threadpool(store.remaining, token)}


@router.get("/me")
async def me(physiq_session: Optional[str] = Cookie(default=None)) -> dict:
    return {"remaining": await run_in_threadpool(store.remaining, physiq_session)}


@asynccontextmanager
async def spend(token: Optional[str], feature: store.Feature):
    """Take one free use, and give it back if the request fails."""
    if await run_in_threadpool(store.remaining, token) is None:
        raise HTTPException(status_code=401, detail="signup_required")
    if not await run_in_threadpool(store.consume, token, feature):
        raise HTTPException(status_code=402, detail="trial_used")
    try:
        yield
    except BaseException:
        await run_in_threadpool(store.refund, token, feature)
        raise
