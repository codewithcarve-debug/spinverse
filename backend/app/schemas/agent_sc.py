from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, Field

class AgentPipelineRequest(BaseModel):
    category: str
    kind: Literal["UNEXPLORED", "REGULAR"]
    how_many: int | None = None