import logging
from contextlib import asynccontextmanager

import httpx
import openai
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from openai import AsyncOpenAI

from flowershopconnector.clients.flower_client import FlowerClient
from flowershopconnector.config import get_settings
from flowershopconnector.routers import flowers
from flowershopconnector.services.flower_image_service import ModelRefusalError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.flower_client = FlowerClient(
        base_url=settings.flower_api_base_url,
        verify_ssl=settings.flower_api_verify_ssl,
    )
    app.state.openai_client = AsyncOpenAI(
        api_key=settings.openai_api_key.get_secret_value()
    )
    try:
        yield
    finally:
        await app.state.flower_client.close()
        await app.state.openai_client.close()


app = FastAPI(title="Flower Shop Agent Service", lifespan=lifespan)
app.include_router(flowers.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


def _error(status: int, detail: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": detail})


@app.exception_handler(ValueError)
async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
    return _error(400, str(exc))


@app.exception_handler(ModelRefusalError)
async def refusal_handler(_: Request, exc: ModelRefusalError) -> JSONResponse:
    return _error(422, f"Model refused: {exc}")


@app.exception_handler(httpx.HTTPError)
async def flower_api_error_handler(_: Request, exc: httpx.HTTPError) -> JSONResponse:
    logger.error("Flower Shop API error: %r", exc)
    return _error(502, "Flower Shop API request failed.")


@app.exception_handler(openai.OpenAIError)
async def openai_error_handler(_: Request, exc: openai.OpenAIError) -> JSONResponse:
    logger.error("OpenAI error: %s", exc)
    return _error(502, "OpenAI request failed.")
