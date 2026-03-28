"""NavAI — FastAPI Backend Entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import (
    routes_router, 
    feedback_router, 
    accessibility_router, 
    users_router, 
    voice_router, 
    assistant_router, 
    buildings_router
)
from db.database import init_db

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="NavAI API",
    description="AI-powered accessible navigation backend",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(routes_router)
app.include_router(feedback_router)
app.include_router(accessibility_router)
app.include_router(users_router)
app.include_router(voice_router)
app.include_router(assistant_router)
app.include_router(buildings_router)




@app.get("/")
async def root():
    return {"message": "NavAI API is running", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}
