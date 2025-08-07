import uuid
from sqlalchemy import Column, ForeignKey, String, Integer, Float, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.core.database import Base

class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    
    # Progress metrics
    total_questions_attempted = Column(Integer, nullable=False, default=0)
    correct_answers = Column(Integer, nullable=False, default=0)
    accuracy_rate = Column(Float, nullable=False, default=0.0)  # Percentage
    average_time_per_question = Column(Float, nullable=True)  # In seconds
    
    # Learning analytics
    difficulty_performance = Column(JSON, nullable=True)  # {"easy": 0.9, "medium": 0.7, "hard": 0.5}
    topic_mastery = Column(JSON, nullable=True)  # Topic-specific performance
    learning_velocity = Column(Float, nullable=True)  # Questions per minute
    
    # Adaptive learning data
    recommended_difficulty = Column(String, nullable=False, default="medium")
    mastery_level = Column(String, nullable=False, default="beginner")  # beginner, intermediate, advanced, expert
    
    # Timestamps
    first_attempt = Column(DateTime, nullable=False, default=datetime.now)
    last_attempt = Column(DateTime, nullable=False, default=datetime.now)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=True, default=datetime.now)
    
    is_deleted = Column(Boolean, nullable=False, default=False)