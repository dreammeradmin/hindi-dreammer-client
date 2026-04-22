from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from core.schemas import UserSignup, UserLogin, TokenResponse, UserResponse, ErrorResponse
from core.security import get_current_user
from services.user_service import UserService
from app.models import User

router = APIRouter()


@router.post(
    "/signup",
    response_model=TokenResponse,
    responses={400: {"model": ErrorResponse}, 409: {"model": ErrorResponse}}
)
async def signup(user_data: UserSignup, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    
    existing = await service.get_user_by_email(user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )
    
    user = await service.create_user(
        email=user_data.email,
        password=user_data.password,
        age_group=user_data.age_group.value if user_data.age_group else "5-8",
        language_level=user_data.language_level.value if user_data.language_level else "beginner"
    )
    
    _, token = await service.authenticate(user_data.email, user_data.password)
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            age_group=user.age_group,
            language_level=user.language_level,
            created_at=user.created_at
        )
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}}
)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    
    result = await service.authenticate(credentials.email, credentials.password)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    user, token = result
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            age_group=user.age_group,
            language_level=user.language_level,
            created_at=user.created_at
        )
    )