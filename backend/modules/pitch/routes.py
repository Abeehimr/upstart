# from contextlib import asynccontextmanager

from fastapi import Depends, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db import User, get_async_session
from backend.users import current_active_user
from .schemas import PitchCreate, PitchRead

import uuid

from .utils import (
    _get_all_pitches,
    _create_pitch,
    _get_pitch_by_id,
    _get_pitches_by_user,
    _delete_pitch
)

router = APIRouter()


@router.get("/", response_model=list[PitchRead])
async def get_pitches(
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    return await _get_all_pitches(db)
    

@router.post("/", status_code=201, response_model=PitchRead)
async def create_pitch(
    pitch: PitchCreate,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    result = await _create_pitch(pitch, user, db)
    return result

@router.get("/<pitch_id>", response_model=PitchRead)
async def get_pitch(
    pitch_id: str,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    return await _get_pitch_by_id(pitch_id, db)

@router.get("/user/<user_id>", response_model=list[PitchRead])
async def get_pitches_by_user(
    user_id: uuid.UUID,    
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    return await _get_pitches_by_user(user_id, db)

@router.get("/me", response_model=list[PitchRead])
async def get_my_pitches(
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    return await _get_pitches_by_user(user.id, db)


@router.delete("/<pitch_id>", status_code=204)
async def delete_pitch(
    pitch_id: uuid.UUID,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    await _delete_pitch(pitch_id, user, db)