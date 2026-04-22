import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class AgeGroup(str, enum.Enum):
    AGE_5_8 = "5-8"
    AGE_8_10 = "8-10"
    AGE_10_12 = "10-12"


class LanguageLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    age_group = Column(String, default=AgeGroup.AGE_5_8.value)
    language_level = Column(String, default=LanguageLevel.BEGINNER.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    stories = relationship("Story", back_populates="user")
    vocabulary = relationship("UserVocabulary", back_populates="user")
    events = relationship("Event", back_populates="user")
    progress = relationship("UserProgress", back_populates="user", uselist=False)