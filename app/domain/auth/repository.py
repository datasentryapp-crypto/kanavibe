import uuid
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.domain.users.models import User
from app.domain.auth.schemas import UserCreateRequest
from app.domain.users.schemas import ProfileUpdateRequest

class AuthRepository:
    async def find_user_by_email(self, db: AsyncSession, email: str) -> User | None:
        result = await db.execute(select(User).where(User.email == email))
        return result.scalars().first()

    async def find_user_by_id(self, db: AsyncSession, user_id: uuid.UUID) -> User | None:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalars().first()

    async def create_user(self, db: AsyncSession, user_data: UserCreateRequest, hashed_pass: str) -> User:
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_pass,
            full_name=user_data.full_name,
            avatar_url=user_data.avatar_url,
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user
    
    async def update_user_profile(self, db: AsyncSession, user_id: uuid.UUID, update_data: ProfileUpdateRequest) -> None:
        update_values = {key: value for key, value in update_data.model_dump().items() if value is not None}

        if update_values:
            stmt = update(User).where(User.id == user_id).values(**update_values)
            await db.execute(stmt)
            await db.commit()
            
    async def update_password(self, db: AsyncSession, user: User, hashed_pass: str):
        user.hashed_password = hashed_pass
        await db.commit()

auth_repository = AuthRepository()