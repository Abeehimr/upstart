# from contextlib import asynccontextmanager

from fastapi import Depends, APIRouter, Response
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db import User, get_async_session, Vote
from backend.users import current_active_user
from .schemas import VoteRead, VoteCreate
from typing import Literal, Optional
import uuid

from .utils import (
    _vote,
    _delete_vote
)

router = APIRouter()

# vote
@router.post("/vote")
async def vote(
    data: VoteCreate,
    response: Response,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session),
) -> Optional[VoteRead]:
    result = await _vote(data.pitch_id, data.value, user, db)
    if result is None:
        response.status_code = 204
        return None
    else:
        response.status_code = 201
        return result
    
    

# delete vote
# @router.delete("/vote", status_code=204)
# async def delete_vote(
#     data: VoteDelete
#     user: User = Depends(current_active_user),
#     db: AsyncSession = Depends(get_async_session)
# ) -> None:
#     await _delete_vote(pitch_id, user, db)
