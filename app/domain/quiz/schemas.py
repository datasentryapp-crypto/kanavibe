from pydantic import BaseModel
import uuid
from datetime import datetime

class CreateQuiz(BaseModel):
    deck_card_id: uuid.UUID
    student_id: uuid.UUID
    total_questions: int

class QuizResponse(BaseModel):
    id: uuid.UUID
    deck_card_id: uuid.UUID
    student_id: uuid.UUID
    score: int
    total_questions: int
    created_at: datetime
    is_deleted: bool

    class Config:
        orm_mode = True
