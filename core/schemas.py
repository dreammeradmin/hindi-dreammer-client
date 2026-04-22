from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from enum import Enum


class AgeGroup(str, Enum):
    AGE_5_8 = "5-8"
    AGE_8_10 = "8-10"
    AGE_10_12 = "10-12"


class LanguageLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class EventType(str, Enum):
    STORY_CREATED = "STORY_CREATED"
    WORD_SAVED = "WORD_SAVED"
    AUDIO_PLAYED = "AUDIO_PLAYED"
    READING_TIME = "READING_TIME"
    LOGIN = "LOGIN"


class Language(str, Enum):
    HINDI = "hi"
    ENGLISH = "en"


class Keyword(BaseModel):
    word: str
    translation: str


class Sentence(BaseModel):
    id: int
    hindi: str
    english: str
    keywords: List[Keyword] = []


class Title(BaseModel):
    hindi: str
    english: str


class Summary(BaseModel):
    hindi: str
    english: str


class StoryOutput(BaseModel):
    title: Title
    age_group: str
    difficulty: str
    sentences: List[Sentence]
    summary: Summary


class KeywordInput(BaseModel):
    word: str
    translation: str


class SentenceInput(BaseModel):
    id: int
    hindi: str
    english: str
    keywords: List[KeywordInput] = []


class TitleInput(BaseModel):
    hindi: str
    english: str


class SummaryInput(BaseModel):
    hindi: str
    english: str


class StoryStructuredInput(BaseModel):
    title: TitleInput
    age_group: str
    difficulty: str
    sentences: List[SentenceInput]
    summary: SummaryInput


class UserSignup(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    age_group: Optional[AgeGroup] = AgeGroup.AGE_5_8
    language_level: Optional[LanguageLevel] = LanguageLevel.BEGINNER


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    age_group: str
    language_level: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    age_group: Optional[AgeGroup] = None
    language_level: Optional[LanguageLevel] = None


class StoryCreate(BaseModel):
    idea: str = Field(min_length=10, max_length=500)
    age_group: Optional[AgeGroup] = None
    language_level: Optional[LanguageLevel] = None


class StoryResponse(BaseModel):
    id: UUID
    idea: str
    created_at: datetime


class StoryContentResponse(BaseModel):
    id: UUID
    story_id: UUID
    hindi_text: str
    english_text: str
    structured_json: dict
    title_hindi: str
    title_english: str
    audio_url: Optional[str] = None


class StoryFullResponse(BaseModel):
    story: StoryResponse
    content: StoryContentResponse


class VocabularySave(BaseModel):
    word: str
    language: Language
    translation: str
    context_sentence: Optional[str] = None


class VocabularyResponse(BaseModel):
    id: UUID
    word: str
    language: str
    translation: str
    context_sentence: Optional[str] = None
    created_at: datetime


class AudioGenerate(BaseModel):
    story_id: UUID
    language: Language = Language.HINDI


class AudioResponse(BaseModel):
    audio_url: str
    story_id: UUID


class EventCreate(BaseModel):
    event_type: EventType
    metadata: Optional[dict] = None


class EventResponse(BaseModel):
    id: UUID
    user_id: UUID
    event_type: str
    metadata: Optional[dict] = None
    created_at: datetime


class Badge(BaseModel):
    id: str
    name: str
    description: str
    icon: str


class ProgressResponse(BaseModel):
    user_id: UUID
    points: int
    level: int
    badges: List[Badge] = []


class ErrorResponse(BaseModel):
    detail: str