import uuid
from sqlalchemy import JSON, Column, ForeignKey, Integer, String, Enum, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.core.database import Base
from sqlalchemy.orm import relationship

class Question(Base):
    __tablename__ = "questions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quiz_id = Column(UUID(as_uuid=True), ForeignKey("quizzes.id"), nullable=False)
    question = Column(String, nullable=False)
    answer = Column(String, nullable=False)
    options = Column(JSON, nullable=True)
    difficulty = Column(Enum("easy", "medium", "hard", name="difficulty_enum"), nullable=False, default="medium")
    order = Column(Integer, nullable=True)  # Order of the question in a quiz
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    is_deleted = Column(Boolean, nullable=False, default=False)

    answers = relationship("Answer", back_populates="question_rel")

class Answer(Base):
    __tablename__ = "answers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    answer = Column(String, nullable=False)
    time_answered = Column(Integer, nullable=True)  # Waktu yang dibutuhkan untuk menjawab dalam detik
    is_correct = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

    question_rel = relationship("Question", back_populates="answers")
