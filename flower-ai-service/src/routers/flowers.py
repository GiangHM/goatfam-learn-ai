from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile

from flowershopconnector.clients.flower_client import FlowerClient
from flowershopconnector.config import Settings, get_settings
from flowershopconnector.dependencies import (
    get_flower_client,
    get_image_service,
    get_recommendation_service,
)
from flowershopconnector.models.flower import FlowerListResponse
from flowershopconnector.models.recommendation import RecommendedFlower, RecommendRequest
from flowershopconnector.models.vision import FlowerImageDescription
from flowershopconnector.services.flower_image_service import FlowerImageService
from flowershopconnector.services.flower_recommendation_service import (
    FlowerRecommendationService,
)

router = APIRouter(prefix="/flowers", tags=["flowers"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


@router.get("", response_model=FlowerListResponse)
async def list_flowers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    client: FlowerClient = Depends(get_flower_client),
) -> FlowerListResponse:
    return await client.get_flowers(page=page, page_size=page_size)


@router.post("/describe-image", response_model=FlowerImageDescription)
async def describe_image(
    file: UploadFile,
    service: FlowerImageService = Depends(get_image_service),
    settings: Settings = Depends(get_settings),
) -> FlowerImageDescription:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(415, f"Unsupported image type: {file.content_type}")

    data = await file.read(settings.max_image_bytes + 1)
    if len(data) > settings.max_image_bytes:
        raise HTTPException(413, f"Image exceeds {settings.max_image_bytes} bytes.")

    return await service.describe_flower_image(data, file.content_type)


@router.post("/recommend", response_model=list[RecommendedFlower])
async def recommend(
    body: RecommendRequest,
    service: FlowerRecommendationService = Depends(get_recommendation_service),
) -> list[RecommendedFlower]:
    return await service.recommend(body.query)
