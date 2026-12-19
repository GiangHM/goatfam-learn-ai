from pydantic import BaseModel, Field

from flowershopconnector.models.flower import Flower


class RecommendRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)


class RecommendedFlower(BaseModel):
    """A catalog flower joined with the model's reason for picking it."""

    flower: Flower
    reason: str
