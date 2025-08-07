import uuid
from pydantic import BaseModel
from typing import List

class SplitMaterialRequest(BaseModel):
    material_id: uuid.UUID

class DeckCardResponse(BaseModel):
    id: uuid.UUID
    content: str
    order: int

class DeckResponse(BaseModel):
    id: uuid.UUID
    material_id: uuid.UUID
    title: str
    cards: List[DeckCardResponse]
