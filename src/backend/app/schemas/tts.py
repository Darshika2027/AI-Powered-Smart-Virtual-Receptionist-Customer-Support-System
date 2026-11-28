from typing import Literal
from pydantic import BaseModel, Field


class TextToSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: Literal["en", "si", "ta"] = "en"
