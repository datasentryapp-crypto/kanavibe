from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domain.questions.services import question_service
from app.domain.questions.schemas import CreateQuestion, DeckCardQuestionsRequest, QuestionRequest
from app.utils.response_util import create_response
from app.core.dependencies import verify_token
from app.utils.question_utils import question_to_dict
import uuid

router = APIRouter()

@router.post("/generate")
async def generate_question_for_quiz(
    quiz_id: uuid.UUID = Query(...),
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    question = await question_service.generate_question_for_quiz(db, quiz_id)
    if not question:
        return create_response(
            success=False,
            message="No question generated or quiz is full",
            status_code=400
        )
    return create_response(
        success=True,
        message="Question generated successfully",
        data=question_to_dict(question),
        status_code=201
    )

@router.get("/{quiz_id}")
async def get_all_questions_for_quiz(
    quiz_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    questions = await question_service.get_all_quiz_questions(db, quiz_id, skip, limit)
    if not questions:
        return create_response(
            success=False,
            message="No questions found for this quiz",
            status_code=404
        )
    return create_response(
        success=True,
        message="Questions fetched successfully",
        data=[question_to_dict(q) for q in questions],
        status_code=200
    )

@router.get("/{question_id}")
async def get_question_by_id(
    question_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    question = await question_service.get_question_by_id(db, question_id)
    if not question:
        return create_response(
            success=False,
            message="Question not found",
            status_code=404
        )
    return create_response(
        success=True,
        message="Question fetched successfully",
        data=question_to_dict(question),
        status_code=200
    )
