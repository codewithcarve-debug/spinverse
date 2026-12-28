from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1)
    target_language: str = Field(..., min_length=1)

class ChatMessage(BaseModel):
    role: str
    content: str

class ConverstationMessage(BaseModel):
    idea_id: UUID
    message: str

class GenerateIdeaRequest(BaseModel):
    category: str


class IdeaUserResponse(BaseModel):
    id: UUID
    username: str
    first_name: str | None
    last_name: str | None
    category: str | None

    class Config:
        from_attributes = True


class AiIdeaCreate(BaseModel):
    user_id: UUID
    category: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=5)


class IdeaCreate(BaseModel):
    category: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=5)


class IdeaResponse(BaseModel):
    id: UUID
    user_id: UUID
    category: str
    title: str
    description: str
    completed: bool
    created_at: datetime
    user: IdeaUserResponse

    class Config:
        from_attributes = True