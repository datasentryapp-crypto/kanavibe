from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domain.answers.services import answer_service
from app.domain.answers.schemas import SubmitAnswerRequest, AnswerResponse
from app.utils.response_util import create_response
from app.core.dependencies import verify_token
import uuid

router = APIRouter()

@router.post("/submit")
async def submit_answer(
    answer_request: SubmitAnswerRequest,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Submit an answer for a question"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    try:
        answer = await answer_service.submit_answer(db, student_id, answer_request)
        return create_response(
            success=True,
            message="Answer submitted successfully",
            data={
                "id": str(answer.id),
                "question_id": str(answer.question_id),
                "is_correct": answer.is_correct,
                "time_answered": answer.time_answered
            },
            status_code=201
        )
    except ValueError as e:
        return create_response(
            success=False,
            message=str(e),
            status_code=400
        )

@router.get("/quiz/{quiz_id}")
async def get_quiz_answers(
    quiz_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get all answers for a quiz by the current student"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    answers = await answer_service.get_student_answers_for_quiz(db, quiz_id, student_id)
    
    return create_response(
        success=True,
        message="Quiz answers retrieved successfully",
        data=[{
            "id": str(answer.id),
            "question_id": str(answer.question_id),
            "answer": answer.answer,
            "is_correct": answer.is_correct,
            "time_answered": answer.time_answered,
            "created_at": answer.created_at.isoformat()
        } for answer in answers],
        status_code=200
    )

@router.get("/question/{question_id}")
async def get_question_answers(
    question_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get all answers for a specific question by the current student"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    answers = await answer_service.get_answers_for_question(db, question_id, student_id)
    
    return create_response(
        success=True,
        message="Question answers retrieved successfully",
        data=[{
            "id": str(answer.id),
            "question_id": str(answer.question_id),
            "answer": answer.answer,
            "is_correct": answer.is_correct,
            "time_answered": answer.time_answered,
            "created_at": answer.created_at.isoformat()
        } for answer in answers],
        status_code=200
    )