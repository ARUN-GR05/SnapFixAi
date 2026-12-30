from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from langchain_core.exceptions import OutputParserException
from openai import OpenAIError
from api import diagnose, manuals, tickets
from auth import router as auth
from database.seed import seed
from services.llm_client import ProviderError, map_provider_error


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed()
    yield


app = FastAPI(title="SnapFix AI", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])
for r in (auth.router, diagnose.router, manuals.router, tickets.router):
    app.include_router(r)


@app.exception_handler(ProviderError)
@app.exception_handler(OpenAIError)
@app.exception_handler(httpx.HTTPError)
@app.exception_handler(OutputParserException)
async def handle_provider_error(_: Request, exc: Exception) -> JSONResponse:
    """Return a clean JSON error instead of HTTP 500 when a model call fails."""
    status_code, detail = map_provider_error(exc)
    return JSONResponse(status_code=status_code, content={"detail": detail})
