from pydantic import BaseModel, ConfigDict
import uuid

class PitchBase(BaseModel):
    title: str
    description: str

class PitchCreate(PitchBase):
    pass

class AuthorInfo(BaseModel):
    username: str
    id: uuid.UUID
    model_config = ConfigDict(from_attributes=True)

class PitchRead(PitchBase):
    id: uuid.UUID
    author: AuthorInfo  # Pydantic reads pitch.author.username automatically
    model_config = ConfigDict(from_attributes=True)