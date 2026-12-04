
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.audit import Audit
from app.schemas.audit import AuditResponse

router = APIRouter(
    prefix="/api/audits",
    tags=["Audits"]
)


@router.get("/")
def get_audits(
    severity: str | None = Query(default=None),
    status: str | None = Query(default=None),
    conversation_id: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Audit)

    # Filter by severity.
    if severity:
        severity = severity.upper()

        if severity not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid severity value"
            )

        query = query.filter(Audit.severity == severity)

    # Filter by audit status.
    if status:
        status = status.lower()

        if status not in ["pending", "completed", "failed"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid audit status"
            )

        query = query.filter(Audit.status == status)

    # Filter by conversation.
    if conversation_id:
        query = query.filter(
            Audit.conversation_id == conversation_id
        )

    total = query.count()

    audits = (
        query.order_by(Audit.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "audits": [
            AuditResponse.model_validate(audit)
            for audit in audits
        ]
    }


@router.get("/{audit_id}", response_model=AuditResponse)
def get_audit(
    audit_id: str,
    db: Session = Depends(get_db)
):
    audit = (
        db.query(Audit)
        .filter(Audit.id == audit_id)
        .first()
    )

    if not audit:
        raise HTTPException(
            status_code=404,
            detail="Audit report not found"
        )

    return audit
