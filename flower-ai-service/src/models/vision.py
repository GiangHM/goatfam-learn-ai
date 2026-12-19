from pydantic import BaseModel, Field

class FlowerImageDescription(BaseModel):
    flower_type: str = Field(
        description="Botanical genus or family, e.g. Rosa."
    )
    common_name: str = Field(
        description="Well-known common name, e.g. Red Rose."
    )
    notable_characteristics: str = Field(
        description="Short description of visual features, colour, shape, and scent if known."
    )

class FlowerRecommendation(BaseModel):
    flower_id: int = Field(
        description="The id of a flower taken from the provided product list."
    )
    reason: str = Field(
        description="One or two sentences explaining why this flower fits the request."
    )


class RecommendationResult(BaseModel):
    recommendations: list[FlowerRecommendation] = Field(
        description="Up to 5 recommendations, best match first."
    )