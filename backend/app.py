from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.db import  create_db_and_tables
from backend.schemas import UserCreate, UserRead
from backend.users import auth_backend, fastapi_users

from backend.modules.user.routes import router as user_router
from backend.modules.pitch.routes import router as pitch_router
from backend.modules.vote.routes import router as vote_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Not needed if you setup a migration system like Alembic
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(
    pitch_router,
    prefix="/pitches",
    tags=["pitches"],
)

app.include_router(
    user_router,
    prefix="/users",
    tags=["users"],
)

app.include_router(
    vote_router,
    prefix="/votes",
    tags=["votes"],
)

app.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"]
)
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)
# app.include_router(
#     fastapi_users.get_reset_password_router(),
#     prefix="/auth",
#     tags=["auth"],
# )
app.include_router(
    fastapi_users.get_verify_router(UserRead),
    prefix="/auth",
    tags=["auth"],
)
# app.include_router(
#     fastapi_users.get_users_router(UserRead, UserUpdate),
#     prefix="/users",
#     tags=["users"],
# )

