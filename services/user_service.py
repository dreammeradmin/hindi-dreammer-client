from datetime import timedelta
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import User
from core.security import get_password_hash, verify_password, create_access_token
from app.config import settings


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_user(
        self,
        email: str,
        password: str,
        age_group: str = "5-8",
        language_level: str = "beginner"
    ) -> User:
        password_hash = get_password_hash(password)
        
        user = User(
            email=email,
            password_hash=password_hash,
            age_group=age_group,
            language_level=language_level
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user

    async def authenticate(self, email: str, password: str) -> Optional[tuple[User, str]]:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        token = create_access_token(data={"sub": str(user.id)}, expires_delta=expires_delta)
        
        return user, token

    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def update_user(
        self,
        user_id: UUID,
        age_group: Optional[str] = None,
        language_level: Optional[str] = None
    ) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if age_group:
            user.age_group = age_group
        if language_level:
            user.language_level = language_level
        
        await self.db.commit()
        await self.db.refresh(user)
        
        return user