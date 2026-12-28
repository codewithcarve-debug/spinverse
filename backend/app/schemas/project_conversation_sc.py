from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str

    class Config:
        from_attributes = True


class IdeaResponse(BaseModel):
    id: UUID
    title: str
    description: str

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: UUID
    idea_id: UUID
    history: str
    idea: IdeaResponse
    user: UserResponse
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True