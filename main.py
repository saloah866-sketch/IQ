import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio

from database import engine, Base
from routers import users, scores
from bot import start_bot, stop_bot

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Database
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Start Telegram Bot in the background
    bot_task = asyncio.create_task(start_bot())
    
    yield
    
    # Shutdown Telegram Bot
    await stop_bot()
    bot_task.cancel()
    try:
        await bot_task
    except asyncio.CancelledError:
        pass

app = FastAPI(lifespan=lifespan, title="Brain Games WebApp API")

# Setup CORS for WebApp
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Since it's Telegram WebApp
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(scores.router)

@app.get("/")
def root():
    return {"status": "ok", "msg": "Brain Games API is running!"}
