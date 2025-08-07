import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.domain.questions.models import Question, Answer
from app.domain.quiz.repository import quiz_repository
from app.domain.questions.schemas import CreateQuestion

class QuestionRepository:
    async def create_question(self, db: AsyncSession, question_data: CreateQuestion) -> Question:
        question = Question(
            quiz_id=question_data.quiz_id,
            question=question_data.question,
            answer=question_data.answer,
            options=question_data.options,
            difficulty=question_data.difficulty
        )
        db.add(question)
        await db.commit()
        await db.refresh(question)
        return question
    
    async def get_question_by_id(self, db: AsyncSession, question_id: uuid.UUID) -> Question | None:
        query = select(Question).where(Question.id == question_id, Question.is_deleted == False)
        result = await db.execute(query)
        question = result.scalar_one_or_none()
        if not question:
            return None
        await db.refresh(question)
        return question
    
    async def get_all_questions(self, db: AsyncSession, quiz_id: uuid.UUID, skip: int = 0, limit: int = 10) -> list[Question]:
        query = (select(Question).where(Question.quiz_id == quiz_id, Question.is_deleted == False).offset(skip).limit(limit))
        result = await db.execute(query)
        return result.scalars().all()

class AnswerRepository:
    async def create_answer(self, db: AsyncSession, answer_data) -> Answer:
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

    async def get_answers_for_deck_card(self, db: AsyncSession, deck_card_id: uuid.UUID, student_id: uuid.UUID) -> list[Answer]:
        # Mengambil semua jawaban untuk pertanyaan yang terkait dengan deck_card_id ini
        # dan untuk student_id tertentu
        query = select(Answer).join(Question).where(
            Question.deck_card_id == deck_card_id,
            Answer.student_id == student_id
        ).order_by(Answer.created_at.desc()) # Urutkan dari yang terbaru
        result = await db.execute(query)
        return result.scalars().all()

question_repository = QuestionRepository()
answer_repository = AnswerRepository()