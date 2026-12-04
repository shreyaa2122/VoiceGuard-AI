from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AuditResponse(BaseModel):

    id: str

    conversation_id: str

    status: str

    risk_score: int

    severity: str

    violations: list

    evaluation_method: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)