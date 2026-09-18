# flowershop

Async Python client for the FlowerEshop API, with Pydantic models validating
and parsing the JSON responses.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Run the example

```bash
python -m flower_eshop_client.main
```

This calls `GET /api/FlowerEshop/Flowers?page=1&pageSize=20` on
`https://localhost:7204` and prints the parsed flowers.

## Notes

- `verify_ssl=False` is set in the example because `localhost:7204` uses a
  self-signed ASP.NET Core dev certificate. Remove/flip this once you're
  pointing at a real host with a valid certificate.
- Field names are converted from the API's camelCase (`unitPrice`) to
  Pythonic snake_case (`unit_price`) via Pydantic `alias`, see
  `src/flower_eshop_client/schemas/flower.py`.