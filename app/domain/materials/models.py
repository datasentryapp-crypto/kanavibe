from datetime import datetime
import uuid
from sqlalchemy import Column, DateTime, String, Boolean, LargeBinary, JSON
from app.core.database import Base
from sqlalchemy.dialects.postgresql import UUID

class Material(Base):
    __tablename__ = "materials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    file_url = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, nullable=True, default=datetime.now)
    updated_at = Column(DateTime, nullable=True, default=datetime.now)
    deleted_at = Column(DateTime, nullable=True)
    created_by = Column(String, nullable=False)
    updated_by = Column(String, nullable=True)
    deleted_by = Column(String, nullable=True)
    is_deleted = Column(Boolean, nullable=True, default=False)
    text_content = Column(String, nullable=True)
    embedding = Column(JSON, nullable=True)