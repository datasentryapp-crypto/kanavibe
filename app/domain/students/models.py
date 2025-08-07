import uuid
from sqlalchemy import JSON, Column, String, Enum, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.core.database import Base
from app.domain.users.schemas import UserRole
from pgvector.sqlalchemy import Vector

class Student(Base):
    __tablename__ = "students"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(String, nullable=False)
    face_embbeding = Column(Vector(128), nullable=True)  # 128-dim embedding
    role = Column(String, nullable=False, default=UserRole.STUDENT)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    is_deleted = Column(Boolean, nullable=False, default=False)