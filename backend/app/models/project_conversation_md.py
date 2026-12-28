import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, backref

from app.core.db import Base


class ProjectHelperConversation(Base):
    __tablename__ = "project_helper_conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    idea_id = Column(UUID(as_uuid=True), ForeignKey("ideas.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    idea = relationship("Idea", backref=backref("project_helper_conversations"))
    user = relationship("User", backref=backref("project_helper_conversations"))

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)