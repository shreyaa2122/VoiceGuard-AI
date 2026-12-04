from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class MessageInput(BaseModel):

    speaker: Literal["agent", "customer"]

    text: str = Field(
        min_length=1,
        max_length=10000
    )


class ConversationCreate(BaseModel):

    agent_id: str = Field(
        min_length=1,
        max_length=100
    )

    customer_id: str = Field(
        min_length=1,
        max_length=100
    )

    messages: list[MessageInput] = Field(
        min_length=1,
        max_length=500
    )


class ConversationResponse(BaseModel):

    id: str

    agent_id: str

    customer_id: str

    messages: list[MessageInput]

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)