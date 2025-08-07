from pydantic import BaseModel
import uuid
from datetime import datetime
from typing import Optional

class CreateAnswer(BaseModel):
    question_id: uuid.UUID
    student_id: uuid.UUID
    answer: str
    time_answered: Optional[int] = None
    is_correct: bool

class AnswerResponse(BaseModel):
    id: uuid.UUID
    question_id: uuid.UUID
    student_id: uuid.UUID
    answer: str
    time_answered: Optional[int]
    is_correct: bool
    created_at: datetime

    class Config:
        orm_mode = True

class SubmitAnswerRequest(BaseModel):
    question_id: uuid.UUID
    answer: str
    time_answered: Optional[int] = None