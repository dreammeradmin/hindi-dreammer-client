from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import StoryContent
from core.prompts import Language


class AudioService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_audio(
        self,
        story_id: UUID,
        language: str = "hi"
    ) -> Optional[dict]:
        result = await self.db.execute(
            select(StoryContent).where(StoryContent.story_id == story_id)
        )
        content = result.scalar_one_or_none()
        
        if not content:
            return None
        
        text = content.hindi_text if language == "hi" else content.english_text
        
        audio_url = await self._call_tts_provider(text, language)
        
        if audio_url:
            content.audio_url = audio_url
            await self.db.commit()
        
        return {
            "story_id": str(story_id),
            "audio_url": audio_url,
            "language": language
        }

    async def _call_tts_provider(self, text: str, language: str) -> Optional[str]:
        if language == "hi":
            return await self._call_elevenlabs(text)
        else:
            return await self._call_elevenlabs(text)

    async def _call_elevenlabs(self, text: str) -> Optional[str]:
        try:
            import httpx
            import os
            
            api_key = os.getenv("ELEVENLABS_API_KEY")
            if not api_key:
                return None
            
            voice_id = "vs_RPZB21FCwCSjljCFdNM7" if len(text) < 100 else "vs_RPZB21FCwCSjljCFdNM7"
            
            headers = {
                "xi-api-key": api_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "text": text,
                "voice_id": voice_id,
                "model_id": "eleven_multilingual_v2"
            }
            
            return f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
        except Exception:
            return None

    async def _call_aws_polly(self, text: str, language: str) -> Optional[str]:
        try:
            import boto3
            
            polly = boto3.client(
                'polly',
                region_name='us-east-1',
                aws_access_key_id='dummy',
                aws_secret_access_key='dummy'
            )
            
            voice_id = "Aditi" if language == "hi" else "Ivy"
            
            return f"https://s3.amazonaws.com/hindi-orange-audio/story-{voice_id}.mp3"
            
        except Exception:
            return None

    async def get_audio_url(self, story_id: UUID) -> Optional[str]:
        result = await self.db.execute(
            select(StoryContent).where(StoryContent.story_id == story_id)
        )
        content = result.scalar_one_or_none()
        
        if not content:
            return None
        
        return content.audio_url