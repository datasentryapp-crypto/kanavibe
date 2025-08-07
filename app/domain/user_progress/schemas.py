from pydantic import BaseModel
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

class CreateUserProgress(BaseModel):
    student_id: uuid.UUID
    deck_id: uuid.UUID

class UpdateProgressRequest(BaseModel):
    quiz_id: uuid.UUID
    total_questions: int
    correct_answers: int
    total_time: Optional[int] = None  # Total time in seconds

class UserProgressResponse(BaseModel):
    id: uuid.UUID
    student_id: uuid.UUID
    deck_id: uuid.UUID
    total_questions_attempted: int
    correct_answers: int
    accuracy_rate: float
    average_time_per_question: Optional[float]
    difficulty_performance: Optional[Dict[str, float]]
    topic_mastery: Optional[Dict[str, Any]]
    learning_velocity: Optional[float]
    recommended_difficulty: str
    mastery_level: str
    first_attempt: datetime
    last_attempt: datetime

    class Config:
        orm_mode = True

class ProgressAnalytics(BaseModel):
    overall_performance: Dict[str, Any]
    difficulty_breakdown: Dict[str, float]
    learning_trends: Dict[str, Any]
    recommendations: Dict[str, str]