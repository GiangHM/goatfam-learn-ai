import json
import logging

from openai import AsyncOpenAI

from flowershopconnector.clients.flower_client import FlowerClient
from flowershopconnector.models.flower import Flower
from flowershopconnector.models.recommendation import RecommendedFlower
from flowershopconnector.models.vision import RecommendationResult
from flowershopconnector.services.flower_image_service import ModelRefusalError

logger = logging.getLogger(__name__)

PAGE_SIZE = 50
MAX_CATALOG_ITEMS = 200

SYSTEM_PROMPT = (
    "You are a florist assistant for an online flower shop. "
    "You are given the shop's product list as JSON and a customer request. "
    "Recommend flowers ONLY from the product list, using their exact ids. "
    "Respect budget, colour, occasion and category hints in the request. "
    "If nothing fits, return an empty list."
)


class FlowerRecommendationService:
    """Recommends flowers from the Flower Shop product JSON using Structured Outputs."""

    def __init__(
        self,
        flower_client: FlowerClient,
        openai_client: AsyncOpenAI,
        model: str,
    ) -> None:
        self._flower_client = flower_client
        self._openai_client = openai_client
        self._model = model

    async def recommend(self, query: str) -> list[RecommendedFlower]:
        if not query or not query.strip():
            raise ValueError("Query must not be empty.")

        catalog = await self._load_catalog()
        if not catalog:
            return []

        products_json = json.dumps(
            [self._to_prompt_item(f) for f in catalog.values()],
            ensure_ascii=False,
        )

        response = await self._openai_client.responses.parse(
            model=self._model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Product list (JSON):\n{products_json}\n\nCustomer request:\n{query}",
                },
            ],
            text_format=RecommendationResult,
        )

        for item in response.output:
            if item.type == "message":
                for part in item.content:
                    if part.type == "refusal":
                        raise ModelRefusalError(part.refusal)
        if response.output_parsed is None:
            raise RuntimeError("Model returned no parsed content.")

        results: list[RecommendedFlower] = []
        seen: set[int] = set()
        for rec in response.output_parsed.recommendations:
            flower = catalog.get(rec.flower_id)
            if flower is None:
                logger.warning("Model returned unknown flower id %s; dropped.", rec.flower_id)
                continue
            if rec.flower_id in seen:
                continue
            seen.add(rec.flower_id)
            results.append(RecommendedFlower(flower=flower, reason=rec.reason))
        return results

    async def _load_catalog(self) -> dict[int, Flower]:
        catalog: dict[int, Flower] = {}
        page = 1
        while len(catalog) < MAX_CATALOG_ITEMS:
            result = await self._flower_client.get_flowers(page=page, page_size=PAGE_SIZE)
            for flower in result.items:
                catalog[flower.id] = flower
            if not result.items or page * result.page_size >= result.total_count:
                break
            page += 1
        return catalog

    @staticmethod
    def _to_prompt_item(flower: Flower) -> dict:
        return {
            "id": flower.id,
            "name": flower.name,
            "price": flower.unit_price,
            "currency": flower.unit_currency,
            "category": flower.category_name,
        }
