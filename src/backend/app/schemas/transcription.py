from pydantic import BaseModel


class TranscriptionResponse(BaseModel):
    text: str
    language: str
    language_name: str
    model: str
