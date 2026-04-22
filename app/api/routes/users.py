from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from core.schemas import UserResponse, UserUpdate, ErrorResponse
from core.security import get_current_user
from services.user_service import UserService
from app.models import User

router = APIRouter()


@router.get(
    "/profile",
    response_model=UserResponse,
    responses={401: {"model": ErrorResponse}}
)
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        age_group=current_user.age_group,
        language_level=current_user.language_level,
        created_at=current_user.created_at
    )


@router.patch(
    "/profile",
    response_model=UserResponse,
    responses={401: {"model": ErrorResponse}}
)
async def update_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = UserService(db)
    
    user = await service.update_user(
        user_id=current_user.id,
        age_group=update_data.age_group.value if update_data.age_group else None,
        language_level=update_data.language_level.value if update_data.language_level else None
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        id=user.id,
        email=user.email,
        age_group=user.age_group,
        language_level=user.language_level,
        created_at=user.created_at
    )