from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domain.quiz.services import quiz_service
from app.domain.quiz.schemas import CreateQuiz
from app.domain.users.schemas import UserRole
from app.utils.response_util import create_response
from app.core.dependencies import require_role, verify_token
import uuid

router = APIRouter()

@router.post("/")
async def create_quiz(
    deck_card_id: uuid.UUID = Query(...),
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    student_id = payload.get("user_id")
    quiz = await quiz_service.create_quiz(db, deck_card_id, student_id)
    return create_response(
        success=True,
        message="Quiz created successfully",
        data={"quiz_id": str(quiz.id), "total_questions": quiz.total_questions},
        status_code=201
    )

@router.get("/{quiz_id}")
async def get_quiz_by_id(
    quiz_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    quiz = await quiz_service.get_quiz_by_id(db, quiz_id)
    if not quiz:
        return create_response(
            success=False,
            message="Quiz not found",
            status_code=404
        )
    return create_response(
        success=True,
        message="Quiz fetched successfully",
        data={
            "id": str(quiz.id),
            "deck_card_id": str(quiz.deck_card_id),
            "student_id": str(quiz.student_id),
            "score": quiz.score,
            "total_questions": quiz.total_questions,
            "created_at": quiz.created_at.isoformat(),
            "is_deleted": quiz.is_deleted
        },
        status_code=200
    )

@router.get("/")
async def get_all_quizzes(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
    role: str = Depends(require_role(UserRole.TEACHER))
):
    quizzes = await quiz_service.get_all_quizzes(db, skip, limit)
    return create_response(
        success=True,
        message="All quizzes fetched successfully",
        data=[{
            "id": str(q.id),
            "deck_card_id": str(q.deck_card_id),
            "student_id": str(q.student_id),
            "score": q.score,
            "total_questions": q.total_questions,
            "created_at": q.created_at.isoformat(),
            "is_deleted": q.is_deleted
        } for q in quizzes],
        status_code=200
    )

@router.get("/student/{student_id}")
async def get_all_quizzes_for_student(
    student_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token)
):
    quizzes = await quiz_service.get_all_quizzes_for_student(db, student_id, skip, limit)
    return create_response(
        success=True,
        message="Quizzes for student fetched successfully",
        data=[{
            "id": str(q.id),
            "deck_card_id": str(q.deck_card_id),
            "student_id": str(q.student_id),
            "score": q.score,
            "total_questions": q.total_questions,
            "created_at": q.created_at.isoformat(),
            "is_deleted": q.is_deleted
        } for q in quizzes],
        status_code=200
    )

@router.get("/count")
async def get_quiz_count(
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    student_id = payload.get("user_id")
    count = await quiz_service.get_all_quizzes_for_student(db, student_id)
    return create_response(
        success=True,
        message="Quiz count fetched successfully",
        data={"count": len(count)},
        status_code=200
    )