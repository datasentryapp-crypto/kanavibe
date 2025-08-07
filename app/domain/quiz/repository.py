import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.quiz.models import Quiz

class QuizRepository:
    async def get_quiz_by_id(self, db: AsyncSession, quiz_id: uuid.UUID) -> Quiz | None:
        query = select(Quiz).where(Quiz.id == quiz_id, Quiz.is_deleted == False)
        result = await db.execute(query)
        quiz = result.scalar_one_or_none()
        if not quiz:
            return None
        await db.refresh(quiz)
        return quiz

    async def create_quiz(self, db: AsyncSession, quiz_data) -> Quiz:
        quiz = Quiz(
            deck_card_id=quiz_data.deck_card_id,
            student_id=quiz_data.student_id,
            total_questions=quiz_data.total_questions
        )
        db.add(quiz)
        await db.commit()
        await db.refresh(quiz)
        return quiz

    async def get_all_quizzes_for_student(self, db: AsyncSession, student_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Quiz]:
        query = select(Quiz).where(Quiz.student_id == student_id, Quiz.is_deleted == False).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_all_quizzes(self, db: AsyncSession, skip: int = 0, limit: int = 10) -> list[Quiz]:
        query = select(Quiz).where(Quiz.is_deleted == False).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

quiz_repository = QuizRepository()
