from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID
from app.database import get_db
from core.schemas import (
    StoryCreate, StoryResponse, StoryContentResponse, StoryFullResponse, ErrorResponse
)
from core.security import get_current_user
from services.story_service import StoryService
from app.models import User

router = APIRouter()


@router.post(
    "/create",
    response_model=StoryFullResponse,
    responses={401: {"model": ErrorResponse}, 400: {"model": ErrorResponse}}
)
async def create_story(
    story_data: StoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = StoryService(db)
    
    result = await service.generate_story(
        user_id=current_user.id,
        idea=story_data.idea,
        age_group=story_data.age_group.value if story_data.age_group else None,
        language_level=story_data.language_level.value if story_data.language_level else None
    )
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to generate story"
        )
    
    return StoryFullResponse(
        story=StoryResponse(
            id=result["story_id"],
            idea=story_data.idea,
            created_at=result["created_at"]
        ),
        content=StoryContentResponse(
            id=result["content_id"],
            story_id=result["story_id"],
            hindi_text=result["hindi_text"],
            english_text=result["english_text"],
            structured_json=result["structured_json"],
            title_hindi=result["title_hindi"],
            title_english=result["title_english"]
        )
    )


@router.get(
    "/{story_id}",
    response_model=StoryFullResponse,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}}
)
async def get_story(
    story_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = StoryService(db)
    
    result = await service.get_story(story_id)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story not found"
        )
    
    return StoryFullResponse(
        story=StoryResponse(
            id=result["story"]["id"],
            idea=result["story"]["idea"],
            created_at=result["story"]["created_at"]
        ),
        content=StoryContentResponse(
            id=result["content"]["id"],
            story_id=result["story"]["id"],
            hindi_text=result["content"]["hindi_text"],
            english_text=result["content"]["english_text"],
            structured_json=result["content"]["structured_json"],
            title_hindi=result["content"]["title_hindi"],
            title_english=result["content"]["title_english"],
            audio_url=result["content"]["audio_url"]
        )
    )


@router.get(
    "/user/{user_id}",
    response_model=List[StoryResponse],
    responses={401: {"model": ErrorResponse}}
)
async def get_user_stories(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0
):
    service = StoryService(db)
    
    stories = await service.get_user_stories(user_id, limit=limit, offset=offset)
    
    return [
        StoryResponse(
            id=story["id"],
            idea=story["idea"],
            created_at=story["created_at"]
        )
        for story in stories
    ]