import uuid

from fastapi_users import schemas
from pydantic import BaseModel


class UserRead(schemas.BaseUser[uuid.UUID]):
    username: str
    bio: str | None = None
    score: int


class UserCreate(schemas.BaseUserCreate):
    username: str
    bio: str | None = None


class UserUpdate(BaseModel):
    username: str | None = None
    bio: str | None = None


class UserPost(BaseModel):
    id: uuid.UUID


    

