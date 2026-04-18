from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from database import Base
from datetime import datetime

# SQLAlchemy Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    scores = relationship("GameScore", back_populates="user")

class GameScore(Base):
    __tablename__ = "game_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    game_name = Column(String, index=True) # e.g. 'reaction', 'number_memory'
    score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="scores")
    
    __table_args__ = (
        Index('idx_game_score', game_name, score),
    )

# Pydantic Schemas for API
class UserBase(BaseModel):
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    phone_number: str | None = None


class ScoreCreate(BaseModel):
    game_name: str
    score: float
    
class ScoreResponse(BaseModel):
    id: int
    game_name: str
    score: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class LeaderboardEntry(BaseModel):
    username: str | None
    first_name: str | None
    score: float
    
    class Config:
        from_attributes = True
