

from sqlalchemy.ext.asyncio import AsyncSession
from backend.db import User, Pitch
from backend.schemas import UserPost
from backend.users import current_active_user, fastapi_users, UserManager
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from .schemas import PitchCreate, PitchRead
import uuid
from fastapi import HTTPException

async def _get_all_pitches(
    db: AsyncSession
) -> list[Pitch]:
    result =  await db.execute(select(Pitch).options(selectinload(Pitch.author)))
    return result.scalars().all()

async def _get_pitch_by_id(
    pitch_id: str,
    db: AsyncSession
) -> Pitch:
    result = await db.execute(select(Pitch).where(Pitch.id == uuid.UUID(pitch_id)).options(selectinload(Pitch.author)))
    return result.scalar_one_or_none()

async def _get_pitches_by_user(
    user_id: uuid.UUID,
    db: AsyncSession
) -> list[Pitch]:
    result =  await db.execute(select(Pitch).where(Pitch.author_id == user_id).options(selectinload(Pitch.author)))
    return result.scalars().all()

async def _create_pitch(
    pitch: PitchCreate,
    user: User,
    db: AsyncSession
) -> Pitch:
    new_pitch = Pitch(
        title=pitch.title,
        description=pitch.description,
        author_id=user.id
    )
    db.add(new_pitch)
    await db.commit()
    await db.refresh(new_pitch) 
    return new_pitch

async def _delete_pitch(
    pitch_id: uuid.UUID,
    user: User,
    db: AsyncSession
) -> None:
    result = await db.execute(select(Pitch).where(Pitch.id == pitch_id))
    pitch = result.scalar_one_or_none()
    if pitch is None:
        raise HTTPException(status_code=404, detail="Pitch not found")
    if pitch.author_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this pitch")
    await db.delete(pitch)
    await db.commit()