import uuid

from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    JSON,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Audit(Base):

    __tablename__ = "audits"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    conversation_id = Column(
        String(36),
        ForeignKey("conversations.id"),
        nullable=False,
        index=True
    )

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    risk_score = Column(
        Integer,
        default=0,
        nullable=False
    )

    severity = Column(
        String(20),
        default="LOW",
        nullable=False
    )

    violations = Column(
        JSON,
        default=list,
        nullable=False
    )

    evaluation_method = Column(
        String(50),
        default="deterministic",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    conversation = relationship(
        "Conversation",
        back_populates="audits"
    )