import uuid
from pydantic import BaseModel, EmailStr

# ==== Request Schemas ====
class UserCreateRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    avatar_url: str | None = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# ==== Response Schemas ====
class UserResponse(BaseModel):
    id_user: uuid.UUID
    email: EmailStr
    full_name: str

class TokenResponse(BaseModel):
    token: str
    token_type: str = "Bearer"
    
class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    password: str