from pydantic import BaseModel, ConfigDict
import uuid
from typing import Literal
class VoteRead(BaseModel):
    user_id: uuid.UUID
    pitch_id: uuid.UUID
    value: Literal[-1, 1]

    model_config = ConfigDict(from_attributes=True)


class VoteCreate(BaseModel):
    pitch_id: uuid.UUID
    value: Literal[-1, 1]

