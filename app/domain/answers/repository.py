import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.answers.models import Answer
from app.domain.answers.schemas import CreateAnswer

class AnswerRepository:
    async def create_answer(self, db: AsyncSession, answer_data: CreateAnswer) -> Answer:
        answer = Answer(
            question_id=answer_data.question_id,
            student_id=answer_data.student_id,
            answer=answer_data.answer,
            time_answered=answer_data.time_answered,
            is_correct=answer_data.is_correct
        )
        db.add(answer)
        await db.commit()
        await db.refresh(answer)
        return answer

    async def get_answers_for_question(self, db: AsyncSession, question_id: uuid.UUID, student_id: uuid.UUID) -> list[Answer]:
        query = select(Answer).where(
            Answer.question_id == question_id,
            Answer.student_id == student_id
        ).order_by(Answer.created_at.desc())
        result = await db.execute(query)
        return result.scalars().all()

    async def get_student_answers_for_quiz(self, db: AsyncSession, quiz_id: uuid.UUID, student_id: uuid.UUID) -> list[Answer]:
        """Get all answers for a specific quiz and student"""
        query = select(Answer).join(
            Question, Answer.question_id == Question.id
        ).where(
            Question.quiz_id == quiz_id,
            Answer.student_id == student_id
        ).order_by(Answer.created_at.desc())
        result = await db.execute(query)
        return result.scalars().all()

answer_repository = AnswerRepository()