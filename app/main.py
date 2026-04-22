from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.routes import auth, stories, vocabulary, audio, gamification, users

app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["auth"])
app.include_router(stories.router, prefix=f"{settings.API_V1_PREFIX}/stories", tags=["stories"])
app.include_router(vocabulary.router, prefix=f"{settings.API_V1_PREFIX}/vocabulary", tags=["vocabulary"])
app.include_router(audio.router, prefix=f"{settings.API_V1_PREFIX}/audio", tags=["audio"])
app.include_router(gamification.router, prefix=f"{settings.API_V1_PREFIX}", tags=["gamification"])
app.include_router(users.router, prefix=f"{settings.API_V1_PREFIX}/user", tags=["user"])


@app.get("/")
async def root():
    return {"message": "Hindi Orange API", "version": settings.VERSION}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}