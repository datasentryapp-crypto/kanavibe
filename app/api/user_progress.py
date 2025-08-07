from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.domain.user_progress.services import user_progress_service
from app.domain.user_progress.schemas import UpdateProgressRequest, UserProgressResponse, ProgressAnalytics
from app.utils.response_util import create_response
from app.core.dependencies import verify_token, require_role
from app.domain.users.schemas import UserRole
import uuid

router = APIRouter()

@router.post("/update")
async def update_progress(
    update_request: UpdateProgressRequest,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Update user progress after completing a quiz"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    try:
        progress = await user_progress_service.update_progress_after_quiz(db, update_request, student_id)
        return create_response(
            success=True,
            message="Progress updated successfully",
            data={
                "id": str(progress.id),
                "accuracy_rate": progress.accuracy_rate,
                "total_questions_attempted": progress.total_questions_attempted,
                "correct_answers": progress.correct_answers,
                "recommended_difficulty": progress.recommended_difficulty,
                "mastery_level": progress.mastery_level
            },
            status_code=200
        )
    except ValueError as e:
        return create_response(
            success=False,
            message=str(e),
            status_code=400
        )

@router.get("/analytics/{deck_id}")
async def get_progress_analytics(
    deck_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive analytics for student progress on a specific deck"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    try:
        analytics = await user_progress_service.get_progress_analytics(db, student_id, deck_id)
        return create_response(
            success=True,
            message="Analytics retrieved successfully",
            data={
                "overall_performance": analytics.overall_performance,
                "difficulty_breakdown": analytics.difficulty_breakdown,
                "learning_trends": analytics.learning_trends,
                "recommendations": analytics.recommendations
            },
            status_code=200
        )
    except ValueError as e:
        return create_response(
            success=False,
            message=str(e),
            status_code=404
        )

@router.get("/student/{student_id}")
async def get_student_progress(
    student_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    payload: dict = Depends(verify_token),
    user: dict = Depends(require_role(UserRole.TEACHER)),
    db: AsyncSession = Depends(get_db)
):
    """Get all progress records for a student (teacher only)"""
    progress_list = await user_progress_service.get_student_all_progress(db, student_id, skip, limit)
    
    return create_response(
        success=True,
        message="Student progress retrieved successfully",
        data=[{
            "id": str(progress.id),
            "deck_id": str(progress.deck_id),
            "total_questions_attempted": progress.total_questions_attempted,
            "correct_answers": progress.correct_answers,
            "accuracy_rate": progress.accuracy_rate,
            "average_time_per_question": progress.average_time_per_question,
            "recommended_difficulty": progress.recommended_difficulty,
            "mastery_level": progress.mastery_level,
            "first_attempt": progress.first_attempt.isoformat(),
            "last_attempt": progress.last_attempt.isoformat()
        } for progress in progress_list],
        status_code=200
    )

@router.get("/my-progress")
async def get_my_progress(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get all progress records for the current student"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    progress_list = await user_progress_service.get_student_all_progress(db, student_id, skip, limit)
    
    return create_response(
        success=True,
        message="Your progress retrieved successfully",
        data=[{
            "id": str(progress.id),
            "deck_id": str(progress.deck_id),
            "total_questions_attempted": progress.total_questions_attempted,
            "correct_answers": progress.correct_answers,
            "accuracy_rate": progress.accuracy_rate,
            "average_time_per_question": progress.average_time_per_question,
            "recommended_difficulty": progress.recommended_difficulty,
            "mastery_level": progress.mastery_level,
            "first_attempt": progress.first_attempt.isoformat(),
            "last_attempt": progress.last_attempt.isoformat()
        } for progress in progress_list],
        status_code=200
    )

@router.get("/deck/{deck_id}")
async def get_deck_progress(
    deck_id: uuid.UUID,
    payload: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Get progress for a specific deck for the current student"""
    student_id = uuid.UUID(payload.get("user_id"))
    
    try:
        progress = await user_progress_service.get_or_create_progress(db, student_id, deck_id)
        return create_response(
            success=True,
            message="Deck progress retrieved successfully",
            data={
                "id": str(progress.id),
                "deck_id": str(progress.deck_id),
                "total_questions_attempted": progress.total_questions_attempted,
                "correct_answers": progress.correct_answers,
                "accuracy_rate": progress.accuracy_rate,
                "average_time_per_question": progress.average_time_per_question,
                "difficulty_performance": progress.difficulty_performance,
                "topic_mastery": progress.topic_mastery,
                "recommended_difficulty": progress.recommended_difficulty,
                "mastery_level": progress.mastery_level,
                "first_attempt": progress.first_attempt.isoformat(),
                "last_attempt": progress.last_attempt.isoformat()
            },
            status_code=200
        )
    except Exception as e:
        return create_response(
            success=False,
            message=f"Error retrieving progress: {str(e)}",
            status_code=500
        )