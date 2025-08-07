import uuid
import random
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.quiz.models import Quiz
from app.domain.quiz.schemas import CreateQuiz
from app.domain.quiz.repository import quiz_repository

class QuizService:
    async def create_quiz(self, db: AsyncSession, deck_card_id: uuid.UUID, student_id: uuid.UUID) -> Quiz:
        total_questions = random.randint(3, 5)
        quiz_data = CreateQuiz(deck_card_id=deck_card_id, student_id=student_id, total_questions=total_questions)
        quiz = await quiz_repository.create_quiz(db, quiz_data)
        return quiz

    async def get_quiz_by_id(self, db: AsyncSession, quiz_id: uuid.UUID) -> Quiz | None:
        return await quiz_repository.get_quiz_by_id(db, quiz_id)

    async def get_all_quizzes_for_student(self, db: AsyncSession, student_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Quiz]:
        return await quiz_repository.get_all_quizzes_for_student(db, student_id, skip, limit)
    
    async def get_all_quizzes(self, db: AsyncSession, skip: int = 0, limit: int = 10) -> list[Quiz]:
        return await quiz_repository.get_all_quizzes(db, skip, limit)

quiz_service = QuizService()
