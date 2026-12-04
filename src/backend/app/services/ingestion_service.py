from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.conversation import Conversation
from app.schemas.conversation import ConversationCreate


def create_conversation(
    db: Session,
    data: ConversationCreate,
    idempotency_key: str | None = None
):
    # First check whether this request was already processed.
    if idempotency_key:
        existing = db.query(Conversation).filter(
            Conversation.idempotency_key == idempotency_key
        ).first()

        if existing:
            return existing, True

    conversation = Conversation(
        agent_id=data.agent_id,
        customer_id=data.customer_id,
        messages=[
            message.model_dump()
            for message in data.messages
        ],
        idempotency_key=idempotency_key
    )

    db.add(conversation)

    try:
        db.commit()
        db.refresh(conversation)

    except IntegrityError:
        db.rollback()

        # Another simultaneous request may have inserted
        # the same idempotency key first.
        if idempotency_key:
            existing = db.query(Conversation).filter(
                Conversation.idempotency_key == idempotency_key
            ).first()

            if existing:
                return existing, True

        raise

    except Exception:
        db.rollback()
        raise

    return conversation, False

