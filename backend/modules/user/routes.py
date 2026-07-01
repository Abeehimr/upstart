# from contextlib import asynccontextmanager

from fastapi import Depends, APIRouter
from backend.db import User
from backend.schemas import UserRead, UserUpdate
from backend.users import current_active_user, fastapi_users, UserManager


router = APIRouter()


@router.get("/test")
async def authenticated_route(user: User = Depends(current_active_user)):
    return {"message": f"Hello {user.email}!"}


@router.get("/me", response_model=UserRead)
async def read_users_me(user: User = Depends(current_active_user)):
    return user

@router.patch("/me", response_model=UserRead)
async def update_users_me(
    user_update: UserUpdate, # from request body
    user: User = Depends(current_active_user), # DI from auth
    user_manager: UserManager = Depends(fastapi_users.get_user_manager)
):    
    updated_user = await user_manager.update(user_update, user)
    return updated_user