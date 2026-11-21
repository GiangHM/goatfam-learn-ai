import base64
import logging

from openai import AsyncOpenAI
from flowershopconnector.models.vision import FlowerImageDescription

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a professional botanist and florist. "
    "When given an image of a flower, identify it and describe it."
)

class ModelRefusalError(Exception):
    """Raised when the model refuses to provide a description for an image."""

class FlowerImageService:
    """Uses the OpenAI API to analyze flower images and provide descriptions."""

    def __init__(self, openai_client: AsyncOpenAI, model: str) -> None:
        self._openai_client = openai_client
        self._model = model

    async def describe_flower_image(
        self, image_bytes: bytes, content_type: str
    ) -> FlowerImageDescription:
        if not image_bytes:
            raise ValueError("Image bytes cannot be empty.")
        if not content_type or not content_type.strip():
            raise ValueError("Content type must not be empty.")

        logger.info("Describing flower image of size %d bytes and content type '%s'.", len(image_bytes), content_type)

        b64_image = base64.b64encode(image_bytes).decode("ascii")
        data_url = f"data:{content_type};base64,{b64_image}"

        completion = await self._openai_client.chat.completions.parse(
            model=self._model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Please identify this flower image:"},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                },
            ],
            response_format=FlowerImageDescription,
        )

        message = completion.choices[0].message
        if message.refusal:
            raise ModelRefusalError(message.refusal)
        if message.parsed is None:
            raise RuntimeError("Model returned no parsed content.")

        return message.parsed

        