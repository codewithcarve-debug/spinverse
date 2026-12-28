
from uuid import UUID

from pydantic import BaseModel


class CategoryCreate(BaseModel):
    category: str


class CategoryResponse(BaseModel):
    id: UUID
    category: str

    class Config:
        from_attributes = True
