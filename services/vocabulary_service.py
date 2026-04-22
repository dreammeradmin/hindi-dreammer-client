from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models import Vocabulary, UserVocabulary, User
from core.prompts import Language


class VocabularyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_word(
        self,
        user_id: UUID,
        word: str,
        language: str,
        translation: str,
        context_sentence: Optional[str] = None
    ) -> dict:
        existing_word = await self.db.execute(
            select(Vocabulary).where(
                and_(
                    Vocabulary.word == word.lower(),
                    Vocabulary.language == language
                )
            )
        )
        vocab_entry = existing_word.scalar_one_or_none()
        
        if not vocab_entry:
            vocab_entry = Vocabulary(
                word=word.lower(),
                language=language,
                translation=translation
            )
            self.db.add(vocab_entry)
            await self.db.commit()
            await self.db.refresh(vocab_entry)
        
        existing_user_vocab = await self.db.execute(
            select(UserVocabulary).where(
                and_(
                    UserVocabulary.user_id == user_id,
                    UserVocabulary.word_id == vocab_entry.id
                )
            )
        )
        user_vocab_entry = existing_user_vocab.scalar_one_or_none()
        
        if not user_vocab_entry:
            user_vocab_entry = UserVocabulary(
                user_id=user_id,
                word_id=vocab_entry.id,
                context_sentence=context_sentence
            )
            self.db.add(user_vocab_entry)
            await self.db.commit()
            await self.db.refresh(user_vocab_entry)
        
        return {
            "id": str(user_vocab_entry.id),
            "word": vocab_entry.word,
            "language": vocab_entry.language,
            "translation": vocab_entry.translation,
            "context_sentence": user_vocab_entry.context_sentence,
            "created_at": user_vocab_entry.created_at.isoformat()
        }

    async def get_user_vocabulary(
        self,
        user_id: UUID,
        language: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> list[dict]:
        query = select(UserVocabulary, Vocabulary).join(
            Vocabulary, UserVocabulary.word_id == Vocabulary.id
        ).where(UserVocabulary.user_id == user_id)
        
        if language:
            query = query.where(Vocabulary.language == language)
        
        query = query.order_by(UserVocabulary.created_at.desc()).limit(limit).offset(offset)
        
        result = await self.db.execute(query)
        rows = result.all()
        
        return [
            {
                "id": str(user_vocab.id),
                "word": vocab.word,
                "language": vocab.language,
                "translation": vocab.translation,
                "context_sentence": user_vocab.context_sentence,
                "created_at": user_vocab.created_at.isoformat()
            }
            for user_vocab, vocab in rows
        ]

    async def delete_user_word(self, user_id: UUID, word_id: UUID) -> bool:
        result = await self.db.execute(
            select(UserVocabulary).where(
                and_(
                    UserVocabulary.user_id == user_id,
                    UserVocabulary.id == word_id
                )
            )
        )
        user_vocab = result.scalar_one_or_none()
        
        if not user_vocab:
            return False
        
        await self.db.delete(user_vocab)
        await self.db.commit()
        
        return True

    async def get_vocabulary_count(self, user_id: UUID) -> int:
        result = await self.db.execute(
            select(UserVocabulary).where(UserVocabulary.user_id == user_id)
        )
        words = result.scalars().all()
        return len(words)