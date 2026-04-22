import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Story(Base):
    __tablename__ = "stories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    idea = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="stories")
    content = relationship("StoryContent", back_populates="story", uselist=False)


class StoryContent(Base):
    __tablename__ = "story_content"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    story_id = Column(UUID(as_uuid=True), ForeignKey("stories.id"), nullable=False, unique=True)
    hindi_text = Column(Text, nullable=False)
    english_text = Column(Text, nullable=False)
    structured_json = Column(JSON, nullable=False)
    title_hindi = Column(String, nullable=False)
    title_english = Column(String, nullable=False)
    audio_url = Column(String, nullable=True)
    
    story = relationship("Story", back_populates="content")