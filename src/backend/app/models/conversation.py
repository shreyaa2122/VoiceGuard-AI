import uuid

from sqlalchemy import Column, String, DateTime, JSON, func
from sqlalchemy.orm import relationship

from app.database import Base


class Conversation(Base):

    __tablename__ = "conversations"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    agent_id = Column(
        String(100),
        nullable=False,
        index=True
    )

    customer_id = Column(
        String(100),
        nullable=False
    )

    messages = Column(
        JSON,
        nullable=False
    )

    idempotency_key = Column(
        String(150),
        unique=True,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    audits = relationship(
        "Audit",
        back_populates="conversation",
        cascade="all, delete-orphan"
    )