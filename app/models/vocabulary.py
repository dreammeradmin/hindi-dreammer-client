import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class Language(str, enum.Enum):
    HINDI = "hi"
    ENGLISH = "en"


class Vocabulary(Base):
    __tablename__ = "vocabulary"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    word = Column(String, nullable=False)
    language = Column(String, nullable=False)
    translation = Column(String, nullable=False)


class UserVocabulary(Base):
    __tablename__ = "user_vocabulary"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    word_id = Column(UUID(as_uuid=True), ForeignKey("vocabulary.id"), nullable=False)
    context_sentence = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="vocabulary")
    word = relationship("Vocabulary")