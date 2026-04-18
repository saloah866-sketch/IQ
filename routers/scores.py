from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from models import GameScore, User, ScoreCreate, ScoreResponse, LeaderboardEntry

router = APIRouter(
    prefix="/scores",
    tags=["scores"],
)


@router.get("/leaderboard/{game_name}", response_model=list[LeaderboardEntry])
async def get_leaderboard(
    game_name: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    """Return the top scores for a given game, joined with user info."""
    result = await db.execute(
        select(User.username, User.first_name, GameScore.score)
        .join(User, GameScore.user_id == User.id)
        .where(GameScore.game_name == game_name)
        .order_by(GameScore.score.desc())
        .limit(limit)
    )
    rows = result.all()
    return [
        LeaderboardEntry(username=r.username, first_name=r.first_name, score=r.score)
        for r in rows
    ]


@router.get("/{telegram_id}", response_model=list[ScoreResponse])
async def get_user_scores(
    telegram_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Return all scores for a user identified by their Telegram ID."""
    user_result = await db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = user_result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    scores_result = await db.execute(
        select(GameScore)
        .where(GameScore.user_id == user.id)
        .order_by(GameScore.created_at.desc())
    )
    return scores_result.scalars().all()


@router.post("/{telegram_id}", response_model=ScoreResponse, status_code=201)
async def submit_score(
    telegram_id: int,
    payload: ScoreCreate,
    db: AsyncSession = Depends(get_db),
):
    """Submit a new score for a user identified by their Telegram ID."""
    user_result = await db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = user_result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    score = GameScore(
        user_id=user.id,
        game_name=payload.game_name,
        score=payload.score,
    )
    db.add(score)
    await db.commit()
    await db.refresh(score)
    return score
