
from sqlalchemy.orm import Session

from app.models.audit import Audit
from app.models.conversation import Conversation
from app.safety.policy_engine import evaluate_conversation
from app.services.risk_service import calculate_risk


def create_audit(db: Session, conversation: Conversation) -> Audit:
    """
    Evaluate a stored conversation and save its audit report.
    """

    # 1. Run deterministic policy checks.
    findings = evaluate_conversation(conversation.messages or [])

    # 2. Calculate the overall risk.
    risk = calculate_risk(findings)

    # 3. Create the audit record.
    audit = Audit(
        conversation_id=conversation.id,
        status="completed",
        risk_score=risk["risk_score"],
        severity=risk["severity"],
        violations=findings,
        evaluation_method="deterministic",
    )

    # 4. Save the report.
    try:
        db.add(audit)
        db.commit()
        db.refresh(audit)
    except Exception:
        db.rollback()
        raise

    return audit
