from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.schemas.audit import AuditResponse
from app.services.audit_service import create_audit

from app.database import get_db
from app.models.conversation import Conversation
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse
)
from app.services.ingestion_service import create_conversation

router = APIRouter(
    prefix="/api/conversations",
    tags=["Conversations"]
)

@router.post("/", status_code=201)
def submit_conversation(
    data: ConversationCreate,
    idempotency_key: str | None = Header(
        default=None,
        alias="Idempotency-Key"
    ),
    db: Session = Depends(get_db)
):

    if idempotency_key and len(idempotency_key) > 150:
        raise HTTPException(
            status_code=400,
            detail="Idempotency key is too long"
        )

    try:
        conversation, duplicate = create_conversation(
            db,
            data,
            idempotency_key
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to store conversation"
        )

    return {
        "message": (
            "Existing conversation returned"
            if duplicate
            else "Conversation successfully created"
        ),
        "duplicate": duplicate,
        "conversation": ConversationResponse.model_validate(
            conversation
        )
    }

@router.get("/")
def get_conversations(
    db: Session = Depends(get_db)
):

    conversations = (
        db.query(Conversation)
        .order_by(Conversation.created_at.desc())
        .all()
    )

    return {
        "total": len(conversations),
        "conversations": [
            ConversationResponse.model_validate(item)
            for item in conversations
        ]
    }

@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return ConversationResponse.model_validate(conversation)


@router.post("/{conversation_id}/audit")
def audit_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    # Find the conversation first.
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    # Evaluate and store the audit.
    try:
        audit = create_audit(db, conversation)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to complete conversation audit"
        )

    return {
        "message": "Conversation audited successfully",
        "audit": AuditResponse.model_validate(audit)
    }
