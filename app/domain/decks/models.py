import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.core.database import Base

class Deck(Base):
    __tablename__ = "decks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    material_id = Column(UUID(as_uuid=True), ForeignKey("materials.id"), nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    created_by = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)

class DeckCard(Base):
    __tablename__ = "deck_cards"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    deck_id = Column(UUID(as_uuid=True), ForeignKey("decks.id"), nullable=False)
    content = Column(Text, nullable=False)
    order = Column(String, nullable=True)
