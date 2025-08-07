import uuid
from pydantic import BaseModel
from typing import Optional, List, Union

# ==== Request Schemas ====
class CreateStudent(BaseModel):
    full_name: str
    face_embbeding: Optional[List[float]] = None
    user_id: str

class LoginStudentRequest(BaseModel):
    photo: bytes

# ==== Response Schemas ====
class StudentResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    role: str

class StudentLoginResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    role: str