from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from core.schemas import VocabularySave, VocabularyResponse, ErrorResponse
from core.security import get_current_user
from services.vocabulary_service import VocabularyService
from app.models import User

router = APIRouter()


@router.post(
    "/save",
    response_model=VocabularyResponse,
    responses={401: {"model": ErrorResponse}}
)
async def save_vocabulary(
    vocab_data: VocabularySave,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = VocabularyService(db)
    
    result = await service.save_word(
        user_id=current_user.id,
        word=vocab_data.word,
        language=vocab_data.language.value,
        translation=vocab_data.translation,
        context_sentence=vocab_data.context_sentence
    )
    
    return VocabularyResponse(
        id=result["id"],
        word=result["word"],
        language=result["language"],
        translation=result["translation"],
        context_sentence=result["context_sentence"],
        created_at=result["created_at"]
    )


@router.get(
    "/user/{user_id}",
    response_model=List[VocabularyResponse],
    responses={401: {"model": ErrorResponse}}
)
async def get_user_vocabulary(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    language: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    service = VocabularyService(db)
    
    words = await service.get_user_vocabulary(
        user_id=user_id,
        language=language,
        limit=limit,
        offset=offset
    )
    
    return [
        VocabularyResponse(
            id=word["id"],
            word=word["word"],
            language=word["language"],
            translation=word["translation"],
            context_sentence=word["context_sentence"],
            created_at=word["created_at"]
        )
        for word in words
    ]


@router.delete(
    "/{word_id}",
    response_model=dict,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}}
)
async def delete_vocabulary(
    word_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = VocabularyService(db)
    
    deleted = await service.delete_user_word(current_user.id, word_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Word not found"
        )
    
    return {"deleted": True}