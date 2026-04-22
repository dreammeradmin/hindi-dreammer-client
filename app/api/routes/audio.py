from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from core.schemas import AudioGenerate, AudioResponse, ErrorResponse
from core.security import get_current_user
from services.audio_service import AudioService
from app.models import User

router = APIRouter()


@router.post(
    "/generate",
    response_model=AudioResponse,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}}
)
async def generate_audio(
    audio_data: AudioGenerate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = AudioService(db)
    
    result = await service.generate_audio(
        story_id=audio_data.story_id,
        language=audio_data.language.value
    )
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story not found"
        )
    
    return AudioResponse(
        audio_url=result["audio_url"],
        story_id=result["story_id"]
    )


@router.get(
    "/story/{story_id}",
    response_model=AudioResponse,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}}
)
async def get_audio(
    story_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = AudioService(db)
    
    audio_url = await service.get_audio_url(story_id)
    
    if not audio_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio not found"
        )
    
    return AudioResponse(
        audio_url=audio_url,
        story_id=story_id
    )