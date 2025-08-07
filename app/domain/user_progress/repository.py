import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.domain.user_progress.models import UserProgress
from app.domain.user_progress.schemas import CreateUserProgress

class UserProgressRepository:
    async def create_progress(self, db: AsyncSession, progress_data: CreateUserProgress) -> UserProgress:
        progress = UserProgress(
            student_id=progress_data.student_id,
            deck_id=progress_data.deck_id
        )
        db.add(progress)
        await db.commit()
        await db.refresh(progress)
        return progress

    async def get_progress_by_student_and_deck(self, db: AsyncSession, student_id: uuid.UUID, deck_id: uuid.UUID) -> UserProgress | None:
        query = select(UserProgress).where(
            UserProgress.student_id == student_id,
            UserProgress.deck_id == deck_id,
            UserProgress.is_deleted == False
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def update_progress(self, db: AsyncSession, progress_id: uuid.UUID, **updates) -> UserProgress | None:
        updates['updated_at'] = datetime.now()
        updates['last_attempt'] = datetime.now()
        
        stmt = update(UserProgress).where(UserProgress.id == progress_id).values(**updates)
        await db.execute(stmt)
        await db.commit()
        
        # Return updated progress
        return await self.get_progress_by_id(db, progress_id)

    async def get_progress_by_id(self, db: AsyncSession, progress_id: uuid.UUID) -> UserProgress | None:
        query = select(UserProgress).where(UserProgress.id == progress_id, UserProgress.is_deleted == False)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_progress_for_student(self, db: AsyncSession, student_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[UserProgress]:
        query = select(UserProgress).where(
            UserProgress.student_id == student_id,
            UserProgress.is_deleted == False
        ).offset(skip).limit(limit).order_by(UserProgress.last_attempt.desc())
        result = await db.execute(query)
        return result.scalars().all()

user_progress_repository = UserProgressRepository()