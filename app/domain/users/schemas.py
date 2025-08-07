import enum
from typing import Optional
from pydantic import BaseModel, EmailStr

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"

class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None

# Skema untuk response data profil pengguna
class UserProfileResponse(BaseModel):
    email: EmailStr
    full_name: str
    avatar_url: Optional[str] = None