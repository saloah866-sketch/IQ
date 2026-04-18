from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from models import User, UserBase

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get("/")
async def list_users(db: AsyncSession = Depends(get_db)):
    """Return all registered users."""
    result = await db.execute(select(User))
    users = result.scalars().all()
    return users


@router.get("/{telegram_id}")
async def get_user(telegram_id: int, db: AsyncSession = Depends(get_db)):
    """Return a single user by their Telegram ID."""
    result = await db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/", status_code=201)
async def create_user(payload: UserBase, db: AsyncSession = Depends(get_db)):
    """Register a new user. Returns the existing record if already present."""
    result = await db.execute(
        select(User).where(User.telegram_id == payload.telegram_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    user = User(
        telegram_id=payload.telegram_id,
        username=payload.username,
        first_name=payload.first_name,
        phone_number=payload.phone_number,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
