from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.core.config import settings
from app.core.database import async_session
from app.domain.users.schemas import UserRole

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=403, detail="Invalid Token")
        if "created_by" not in payload:
            payload["created_by"] = user_id
        return {"user_id": user_id, "role": payload.get("role"), "created_by": payload.get("created_by")}
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid Token")
    
def require_role(required_role: UserRole):
    def role_checker(
        payload: dict = Depends(verify_token)
    ) -> dict:
        user_role = payload.get("role")
        if not user_role or user_role != required_role.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )
        return payload
    return role_checker
