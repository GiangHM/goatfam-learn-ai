from fastapi import Depends, Request
from openai import AsyncOpenAI

from flowershopconnector.clients.flower_client import FlowerClient
from flowershopconnector.config import Settings, get_settings
from flowershopconnector.services.flower_image_service import FlowerImageService
from flowershopconnector.services.flower_recommendation_service import (
    FlowerRecommendationService,
)


def get_flower_client(request: Request) -> FlowerClient:
    return request.app.state.flower_client


def get_openai_client(request: Request) -> AsyncOpenAI:
    return request.app.state.openai_client


def get_image_service(
    openai_client: AsyncOpenAI = Depends(get_openai_client),
    settings: Settings = Depends(get_settings),
) -> FlowerImageService:
    return FlowerImageService(openai_client, settings.openai_model)


def get_recommendation_service(
    flower_client: FlowerClient = Depends(get_flower_client),
    openai_client: AsyncOpenAI = Depends(get_openai_client),
    settings: Settings = Depends(get_settings),
) -> FlowerRecommendationService:
    return FlowerRecommendationService(flower_client, openai_client, settings.openai_model)
