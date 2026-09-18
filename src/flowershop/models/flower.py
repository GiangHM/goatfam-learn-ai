from pydantic import BaseModel, Field, ConfigDict

class Flower (BaseModel):
    id: int
    name: str
    unit_price: float = Field(alias="unitPrice", gt=0)
    unit_currency: str = Field(alias="unitCurrency")
    category_name: str = Field(alias="categoryName")
    image: str

class FlowerListResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[Flower]
    total_count: int = Field(alias="totalCount")
    page: int
    page_size: int = Field(alias="pageSize")

