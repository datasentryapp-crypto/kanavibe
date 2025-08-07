from pydantic import BaseModel
import uuid
from typing import List, Optional
from datetime import datetime

class CreateQuestion(BaseModel):
    quiz_id: uuid.UUID
    question: str
    answer: str
    options: List[str]
    difficulty: Optional[str] = "medium"

class QuestionRequest(BaseModel):
    question_id: uuid.UUID

class DeckCardQuestionsRequest(BaseModel):
    quiz_id: uuid.UUID

class QuestionResponse(CreateQuestion):
    id: uuid.UUID
    created_at: datetime
    is_deleted: bool

    class Config:
        orm_mode = True
    created_at: datetime
    is_deleted: bool

    class Config:
        orm_mode = True

class QuizCreate(BaseModel):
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
