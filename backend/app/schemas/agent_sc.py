from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, Field


class AgentSinglePipelineRequest(BaseModel):
    category: str
    kind: Literal["UNEXPLORED", "REGULAR"]

class AgentHowManyPipelineRequest(BaseModel):
    category: str
    kind: Literal["UNEXPLORED", "REGULAR"]
    how_many: int = None