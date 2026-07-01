from fastapi import HTTPException, status

from sqlalchemy.ext.asyncio import AsyncSession
from backend.db import User, Pitch, Vote
from backend.schemas import UserPost
from backend.users import current_active_user, fastapi_users, UserManager
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import uuid
from typing import Literal

async def _vote(
    pitch_id: uuid.UUID,
    value: Literal[-1, 1],
    user: User,
    db: AsyncSession
)-> Vote | None:
    # Check if the pitch exists
    pitch = await db.execute(select(Pitch).where(Pitch.id == pitch_id))
    pitch = pitch.scalar_one_or_none()
    if pitch is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pitch not found.")
    # Check if the user has already voted on this pitch

    vote = await db.execute(select(Vote).where(Vote.user_id == user.id, Vote.pitch_id == pitch_id))
    vote = vote.scalar_one_or_none()
    if vote is not None:
        if vote.value == value: # toggle it off
            await _delete_vote_instance(vote, pitch , db)
            return None
        else:
            pitch.score += 2*value
            vote.value = value
    else:
        vote = Vote(
            user_id=user.id,
            pitch_id=pitch_id,
            value=value
        )
        db.add(vote)
        pitch.score += value
    await db.commit()
    await db.refresh(vote)
    return vote

async def _delete_vote(
    pitch_id: uuid.UUID,
    user: User,
    db: AsyncSession
) -> None:
    vote = await db.execute(select(Vote).where(Vote.user_id == user.id, Vote.pitch_id == pitch_id))
    vote = vote.scalar_one_or_none()
    if vote is None:
        raise ValueError("You have not voted on this pitch.")
    else:
        await _delete_vote_instance(vote, vote.pitch, db)

async def _delete_vote_instance(
    vote: Vote,
    pitch: Pitch,
    db: AsyncSession
) -> None: 
    pitch.score -= vote.value
    await db.delete(vote)
    await db.commit()