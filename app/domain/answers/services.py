import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.answers.models import Answer
from app.domain.answers.schemas import CreateAnswer, SubmitAnswerRequest
from app.domain.answers.repository import answer_repository
from app.domain.questions.repository import question_repository
from app.utils.question_utils import is_answer_correct

class AnswerService:
    async def submit_answer(self, db: AsyncSession, student_id: uuid.UUID, answer_request: SubmitAnswerRequest) -> Answer:
        """Submit an answer for a question"""
        # Get the question to check correctness
        question = await question_repository.get_question_by_id(db, answer_request.question_id)
        if not question:
            raise ValueError("Question not found")
        
        # Check if answer is correct
        is_correct = is_answer_correct(question, answer_request.answer)
        
        # Create answer data
        answer_data = CreateAnswer(
            question_id=answer_request.question_id,
            student_id=student_id,
            answer=answer_request.answer,
            time_answered=answer_request.time_answered,
            is_correct=is_correct
        )
        
        return await answer_repository.create_answer(db, answer_data)

    async def get_student_answers_for_quiz(self, db: AsyncSession, quiz_id: uuid.UUID, student_id: uuid.UUID) -> list[Answer]:
        """Get all answers submitted by a student for a specific quiz"""
        return await answer_repository.get_student_answers_for_quiz(db, quiz_id, student_id)

    async def get_answers_for_question(self, db: AsyncSession, question_id: uuid.UUID, student_id: uuid.UUID) -> list[Answer]:
        """Get all answers for a specific question by a student"""
        return await answer_repository.get_answers_for_question(db, question_id, student_id)

answer_service = AnswerService()