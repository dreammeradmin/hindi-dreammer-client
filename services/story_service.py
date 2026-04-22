import json
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from app.models import Story, StoryContent, User, Event, EventType
from core.prompts import SYSTEM_PROMPT, build_user_prompt
from core.validators import extract_json_from_response, clean_and_repair_json, validate_story_structure
from services.gamification_service import GamificationService


class StoryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_story(
        self,
        user_id: UUID,
        idea: str,
        age_group: Optional[str] = None,
        language_level: Optional[str] = None,
        rag_context: str = ""
    ) -> Optional[dict]:
        user_result = await self.db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        
        if not user:
            return None
        
        story_age_group = age_group or user.age_group or "5-8"
        story_level = language_level or user.language_level or "beginner"
        
        story = Story(user_id=user_id, idea=idea)
        self.db.add(story)
        await self.db.commit()
        await self.db.refresh(story)
        
        user_prompt = build_user_prompt(idea, story_age_group, story_level, rag_context)
        
        generated_data = await self._call_llm(user_prompt)
        
        if not generated_data:
            generated_data = await self._retry_with_repair(user_prompt)
        
        if not generated_data:
            return None
        
        hindi_text = " ".join([s["hindi"] for s in generated_data["sentences"]])
        english_text = " ".join([s["english"] for s in generated_data["sentences"]])
        
        story_content = StoryContent(
            story_id=story.id,
            hindi_text=hindi_text,
            english_text=english_text,
            structured_json=generated_data,
            title_hindi=generated_data["title"]["hindi"],
            title_english=generated_data["title"]["english"]
        )
        self.db.add(story_content)
        await self.db.commit()
        
        await self._log_event(user_id, EventType.STORY_CREATED, {"story_id": str(story.id)})
        
        return {
            "story_id": str(story.id),
            "content_id": str(story_content.id),
            "title_hindi": generated_data["title"]["hindi"],
            "title_english": generated_data["title"]["english"],
            "hindi_text": hindi_text,
            "english_text": english_text,
            "structured_json": generated_data
        }

    async def _call_llm(self, prompt: str) -> Optional[dict]:
        try:
            import httpx
            
            api_key = "dummy-key-for-now"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "gpt-4o",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            return None
            
        except Exception:
            return None

    async def _retry_with_repair(self, original_prompt: str) -> Optional[dict]:
        try:
            import httpx
            
            return None
            
        except Exception:
            return None

    async def get_story(self, story_id: UUID) -> Optional[dict]:
        result = await self.db.execute(
            select(Story).where(Story.id == story_id)
        )
        story = result.scalar_one_or_none()
        
        if not story:
            return None
        
        content_result = await self.db.execute(
            select(StoryContent).where(StoryContent.story_id == story_id)
        )
        content = content_result.scalar_one_or_none()
        
        return {
            "story": {
                "id": str(story.id),
                "idea": story.idea,
                "created_at": story.created_at.isoformat()
            },
            "content": {
                "id": str(content.id) if content else None,
                "hindi_text": content.hindi_text if content else None,
                "english_text": content.english_text if content else None,
                "structured_json": content.structured_json if content else None,
                "title_hindi": content.title_hindi if content else None,
                "title_english": content.title_english if content else None,
                "audio_url": content.audio_url if content else None
            }
        }

    async def get_user_stories(self, user_id: UUID, limit: int = 20, offset: int = 0) -> list[dict]:
        result = await self.db.execute(
            select(Story)
            .where(Story.user_id == user_id)
            .order_by(Story.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        stories = result.scalars().all()
        
        return [
            {
                "id": str(story.id),
                "idea": story.idea,
                "created_at": story.created_at.isoformat()
            }
            for story in stories
        ]

    async def update_audio_url(self, story_id: UUID, audio_url: str) -> bool:
        result = await self.db.execute(
            select(StoryContent).where(StoryContent.story_id == story_id)
        )
        content = result.scalar_one_or_none()
        
        if not content:
            return False
        
        content.audio_url = audio_url
        await self.db.commit()
        
        return True

    async def _log_event(self, user_id: UUID, event_type: EventType, metadata: dict):
        event = Event(user_id=user_id, event_type=event_type.value, metadata=metadata)
        self.db.add(event)
        await self.db.commit()
        
        gamification = GamificationService(self.db)
        await gamification.process_event(user_id, event_type, metadata)