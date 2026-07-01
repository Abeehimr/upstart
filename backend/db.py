from collections.abc import AsyncGenerator
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import Depends
from fastapi_users.db import SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from sqlalchemy import String, Text, CheckConstraint, ForeignKey, func, UniqueConstraint, SmallInteger
from backend.config import Config

DATABASE_URL = Config.DATABASE_URL


class Base(DeclarativeBase):
    pass


class User(SQLAlchemyBaseUserTableUUID, Base):
    username: Mapped[str] = mapped_column(String(30),unique=True, index=True)
    bio: Mapped[Optional[str]] = mapped_column(Text)
    score: Mapped[int] = mapped_column(default=0)
    pitches: Mapped[List["Pitch"]] = relationship(back_populates="author", cascade="all, delete-orphan")
    
    votes: Mapped[list["Vote"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class Pitch(Base):
    __tablename__ = "pitch"
    __table_args__ = (
        CheckConstraint("length(title) > 0", name="pitch_title_not_empty"),
        CheckConstraint("length(description) > 0", name="pitch_description_not_empty"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(100))
    score: Mapped[int] = mapped_column(default=0)
    description: Mapped[str] = mapped_column(Text)
    author_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id"))
    author: Mapped["User"] = relationship(back_populates="pitches")

    votes: Mapped[list["Vote"]] = relationship(back_populates="pitch", cascade="all, delete-orphan")
    
    created_at: Mapped[datetime] = mapped_column(default=func.now())

class Vote(Base):
    __tablename__ = "vote"
    __table_args__ = (
        UniqueConstraint("user_id", "pitch_id", name="one_vote_per_user_per_pitch"),
        CheckConstraint("value IN (1, -1)", name="vote_value_must_be_1_or_neg1"),
    )
    pitch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pitch.id"),primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id"),primary_key=True)
    value: Mapped[int] = mapped_column(SmallInteger)  # +1 or -1

    # relationships
    user: Mapped["User"] = relationship(back_populates="votes")
    pitch: Mapped["Pitch"] = relationship(back_populates="votes")

# class Comment(Base):
#     __tablename__ = "comment"
#     __table_args__ = (
#         CheckConstraint("length(body) > 0", name="comment_body_not_empty"),
#     )

#     id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
#     pitch_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("pitch.id"), nullable=False)
#     author_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id"), nullable=False)
#     parent_comment_id: Mapped[int | None] = mapped_column(
#         ForeignKey("comment.id"), nullable=True
#     )
#     body: Mapped[str] = mapped_column(Text, nullable=False)
#     is_deleted: Mapped[bool] = mapped_column(default=False) # for soft deletion
#     created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))

#     # relationships
#     author: Mapped["User"] = relationship(back_populates="comments")
#     pitch: Mapped["Pitch"] = relationship(back_populates="comments")
#     replies: Mapped[list["Comment"]] = relationship(back_populates="parent")
#     parent: Mapped["Comment | None"] = relationship(back_populates="replies", remote_side="Comment.id")
    

engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)