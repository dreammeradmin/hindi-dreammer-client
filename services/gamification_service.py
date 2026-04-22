from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Event, UserProgress, Event as EventModel


POINTS_CONFIG = {
    "STORY_CREATED": 10,
    "WORD_SAVED": 5,
    "AUDIO_PLAYED": 3,
    "READING_TIME": 2,
    "LOGIN": 1
}

LEVEL_THRESHOLDS = [
    0, 50, 150, 300, 500, 750, 1000, 1500, 2000, 3000
]

BADGES = [
    {"id": "first_story", "name": "Story Starter", "description": "Create your first story", "icon": "📖"},
    {"id": "ten_stories", "name": "Story Teller", "description": "Create 10 stories", "icon": "✍️"},
    {"id": "word_collector", "name": "Word Collector", "description": "Save 10 words", "icon": "📝"},
    {"id": "daily_reader", "name": "Daily Reader", "description": "Read 7 days in a row", "icon": "📅"},
    {"id": "explorer", "name": "Explorer", "description": "Try different age groups", "icon": "🧭"}
]


class GamificationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_progress(self, user_id: UUID) -> UserProgress:
        result = await self.db.execute(
            select(UserProgress).where(UserProgress.user_id == user_id)
        )
        progress = result.scalar_one_or_none()
        
        if not progress:
            progress = UserProgress(
                user_id=user_id,
                points=0,
                level=1,
                badges=[]
            )
            self.db.add(progress)
            await self.db.commit()
            await self.db.refresh(progress)
        
        return progress

    async def process_event(
        self,
        user_id: UUID,
        event_type: str,
        metadata: Optional[dict] = None
    ):
        progress = await self.get_or_create_progress(user_id)
        
        points_to_add = POINTS_CONFIG.get(event_type, 0)
        
        if points_to_add > 0:
            progress.points += points_to_add
            
            old_level = progress.level
            new_level = self._calculate_level(progress.points)
            
            if new_level > old_level:
                progress.level = new_level
            
            await self._check_and_award_badges(user_id, progress, event_type, metadata)
            
            await self.db.commit()
            await self.db.refresh(progress)
        
        return {
            "points": progress.points,
            "level": progress.level,
            "points_added": points_to_add
        }

    async def log_event(
        self,
        user_id: UUID,
        event_type: str,
        metadata: Optional[dict] = None
    ) -> EventModel:
        event = EventModel(
            user_id=user_id,
            event_type=event_type,
            metadata=metadata
        )
        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)
        
        await self.process_event(user_id, event_type, metadata)
        
        return event

    async def get_progress(self, user_id: UUID) -> dict:
        progress = await self.get_or_create_progress(user_id)
        
        return {
            "user_id": str(progress.user_id),
            "points": progress.points,
            "level": progress.level,
            "badges": progress.badges or [],
            "next_level_points": self._get_next_level_points(progress.level)
        }

    async def get_leaderboard(self, limit: int = 10) -> list[dict]:
        result = await self.db.execute(
            select(UserProgress)
            .order_by(UserProgress.points.desc())
            .limit(limit)
        )
        rankings = result.scalars().all()
        
        return [
            {
                "rank": i + 1,
                "user_id": str(r.user_id),
                "points": r.points,
                "level": r.level
            }
            for i, r in enumerate(rankings)
        ]

    def _calculate_level(self, points: int) -> int:
        level = 1
        for threshold in LEVEL_THRESHOLDS:
            if points >= threshold:
                level = LEVEL_THRESHOLDS.index(threshold) + 1
            else:
                break
        return min(level, len(LEVEL_THRESHOLDS))

    def _get_next_level_points(self, current_level: int) -> int:
        if current_level >= len(LEVEL_THRESHOLDS):
            return LEVEL_THRESHOLDS[-1]
        return LEVEL_THRESHOLDS[current_level]

    async def _check_and_award_badges(
        self,
        user_id: UUID,
        progress: UserProgress,
        event_type: str,
        metadata: Optional[dict] = None
    ):
        current_badges = progress.badges or []
        badge_ids = [b["id"] for b in current_badges]
        
        new_badges = []
        
        if event_type == "STORY_CREATED" and "first_story" not in badge_ids:
            new_badges.append(BADGES[0])
        
        await self.db.refresh(progress)
        current_badges = progress.badges or []
        
        all_badges = current_badges + new_badges
        unique_badges = {b["id"]: b for b in all_badges}.values()
        progress.badges = list(unique_badges)
        
        if new_badges:
            await self.db.commit()