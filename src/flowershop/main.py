import asyncio

from flowershop.clients.flower_client import FlowerClient

async def main() -> None:

    async with FlowerClient(verify_ssl=False) as client:
        result = await client.get_flowers(page=1, page_size=20)

    print(f"Page {result.page} of flowers ({result.total_count} total):\n")
    for flower in result.items:
        print(f"  [{flower.id}] {flower.name} - {flower.unit_price:,.0f} {flower.unit_currency}"
              f" ({flower.category_name})")
 
 
if __name__ == "__main__":
    asyncio.run(main())