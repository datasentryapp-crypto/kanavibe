import uuid
from pydantic import BaseModel
from typing import Optional, List

# ==== Request Schemas ====
class UploadMaterial(BaseModel):
    title: str
    file_url: str
    user_id: uuid.UUID

# ==== Response Schemas ====
class MaterialResponse(BaseModel):
    id: uuid.UUID
    title: str
    file_url: str
    text_content: Optional[str] = None