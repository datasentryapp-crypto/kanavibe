from jose import JWTError
import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.auth.schemas import ResetPasswordRequest, UserCreateRequest, LoginRequest
from app.domain.auth.repository import auth_repository
from app.core.security import create_password_reset_token, get_password_hash, verify_password, create_access_token
from app.domain.users.models import User
from app.utils.email_util import send_reset_password_email
from app.core.config import settings

class AuthService:
    async def register_user(self, db: AsyncSession, user_data: UserCreateRequest) -> User | None:
        existing_user = await auth_repository.find_user_by_email(db, user_data.email)
        if existing_user:
            return None  # Email sudah ada

        hashed_password = get_password_hash(user_data.password)
        new_user = await auth_repository.create_user(db, user_data, hashed_password)
        return new_user

    async def login_user(self, db: AsyncSession, login_data: LoginRequest) -> str | None:
        user = await auth_repository.find_user_by_email(db, login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            return None

        # Sertakan user.id dan user.role di dalam token
        token_data = {"sub": str(user.id), "role": user.role.value}
        token = create_access_token(data=token_data)
        return token
    
    async def request_password_reset(self, db: AsyncSession, email: str) -> str | None:
        """
        Mencari user, membuat token reset, dan mengirim email.
        Mengembalikan token jika user ada, jika tidak mengembalikan None.
        """
        user = await auth_repository.find_user_by_email(db, email)
        if not user:
            return None # User tidak ditemukan

        reset_token = create_password_reset_token(email=user.email)
        await send_reset_password_email(email_to=user.email, reset_token=reset_token)
        return reset_token

    async def reset_password(self, db: AsyncSession, token: str, new_password_data: ResetPasswordRequest) -> bool:
        """
        Memverifikasi token, mencari user, dan memperbarui password.
        Mengembalikan True jika sukses, False jika gagal.
        """
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
            if payload.get("purpose") != "password-reset":
                return False # Tujuan token salah

            email = payload.get("sub")
            if email is None:
                return False

        except JWTError:
            return False # Token tidak valid atau kedaluwarsa

        user = await auth_repository.find_user_by_email(db, email)
        if not user:
            return False # User tidak lagi ada

        hashed_password = get_password_hash(new_password_data.password)
        await auth_repository.update_password(db, user, hashed_password)
        return True


auth_service = AuthService()