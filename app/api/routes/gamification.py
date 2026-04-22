from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from core.schemas import EventCreate, EventResponse, ProgressResponse, ErrorResponse, Badge
from core.security import get_current_user
from services.gamification_service import GamificationService
from app.models import User

router = APIRouter()


@router.post(
    "/events",
    response_model=EventResponse,
    responses={401: {"model": ErrorResponse}}
)
async def log_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = GamificationService(db)
    
    event = await service.log_event(
        user_id=current_user.id,
        event_type=event_data.event_type.value,
        metadata=event_data.metadata
    )
    
    return EventResponse(
        id=event.id,
        user_id=event.user_id,
        event_type=event.event_type,
        metadata=event.metadata,
        created_at=event.created_at
    )


@router.get(
    "/progress/{user_id}",
    response_model=ProgressResponse,
    responses={401: {"model": ErrorResponse}}
)
async def get_progress(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = GamificationService(db)
    
    progress = await service.get_progress(user_id)
    
    return ProgressResponse(
        user_id=progress["user_id"],
        points=progress["points"],
        level=progress["level"],
        badges=[Badge(**b) for b in progress["badges"]]
    )


@router.get(
    "/leaderboard",
    response_model=list,
    responses={401: {"model": ErrorResponse}}
)
async def get_leaderboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 10
):
    service = GamificationService(db)
    
    leaderboard = await service.get_leaderboard(limit=limit)
    
    return leaderboard