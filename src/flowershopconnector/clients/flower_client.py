import httpx

from flowershopconnector.models.flower import FlowerListResponse

DEFAULT_BASE_URL = "http://flowershop-uat.goatfam.com/api/FlowerEshop"

class FlowerClient:
    """Thin async wrapper around the FlowerEshop /Flowers endpoint.
 
    Usage:
        async with FlowerClient() as client:
            page = await client.get_flowers(page=1, page_size=20)
    """

    def __init__(self, base_url: str = DEFAULT_BASE_URL, verify_ssl: bool = True) -> None:
        self._base_url = base_url
        self._client = httpx.AsyncClient(base_url=self._base_url, verify=verify_ssl)

    async def __aenter__(self) -> "FlowerClient":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    async def get_flowers(self, page: int = 1, page_size: int = 20) -> FlowerListResponse:

        response = await self._client.get(
            "/Flowers",
            params={"page": page, "pageSize": page_size},
        )

        response.raise_for_status()

        return FlowerListResponse.model_validate(response.json())