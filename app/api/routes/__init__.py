from .stories import router as stories_router
from .vocabulary import router as vocabulary_router
from .audio import router as audio_router
from .gamification import router as gamification_router
from .auth import router as auth_router
from .users import router as users_router

__all__ = ['stories_router', 'vocabulary_router', 'audio_router', 'gamification_router', 'auth_router', 'users_router']