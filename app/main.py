from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from openai import AuthenticationError, RateLimitError, BadRequestError
from app.config import get_settings
from app.services.access_store import get_engine
from app.routers import access, analysis, program, chat

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Validate config on startup — fail fast before accepting traffic
    get_settings()
    get_engine()
    yield


app = FastAPI(
    title="Physiq API",
    description="AI-powered body analysis, program generation, and fitness coaching.",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── OpenAI error handlers ──────────────────────────────────────────────────────

@app.exception_handler(AuthenticationError)
async def openai_auth_error(_: Request, exc: AuthenticationError):
    return JSONResponse(status_code=500, content={"detail": "Invalid OpenAI API key.", "code": "openai_auth"})


@app.exception_handler(RateLimitError)
async def openai_rate_limit(_: Request, exc: RateLimitError):
    return JSONResponse(status_code=429, content={"detail": "OpenAI rate limit reached. Please retry.", "code": "rate_limit"})


@app.exception_handler(BadRequestError)
async def openai_bad_request(_: Request, exc: BadRequestError):
    return JSONResponse(status_code=422, content={"detail": str(exc), "code": "openai_bad_request"})


# ── Routers ────────────────────────────────────────────────────────────────────

API_PREFIX = "/api/v1"

app.include_router(access.router, prefix=API_PREFIX)
app.include_router(analysis.router, prefix=API_PREFIX)
app.include_router(program.router, prefix=API_PREFIX)
app.include_router(chat.router, prefix=API_PREFIX)


@app.get("/health", tags=["Meta"])
async def health():
    return {"status": "ok"}


# ── Frontend ───────────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/", include_in_schema=False)
async def serve_ui():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/confidentialite", include_in_schema=False)
async def serve_privacy():
    return FileResponse(FRONTEND_DIR / "confidentialite.html")
