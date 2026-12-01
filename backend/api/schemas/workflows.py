from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class WorkflowCreate(BaseModel):
    project_name: str = Field(min_length=2, max_length=160)
    story: str = Field(min_length=20, max_length=20_000)
    stack: dict[str, str] = Field(default_factory=lambda: {"backend": "Python + FastAPI", "orchestration": "LangGraph"})
    constraints: str = Field(default="", max_length=8_000)


class DecisionInput(BaseModel):
    decision: str
    feedback: str = Field(default="", max_length=8_000)


class EventOutput(ORMModel):
    from_state: str | None
    to_state: str
    actor: str
    details: dict
    created_at: datetime


class ReviewOutput(ORMModel):
    decision: str
    feedback: str
    created_at: datetime


class WorkflowOutput(ORMModel):
    id: str
    project_name: str
    story: str
    constraints: str
    stack: dict
    state: str
    iteration: int
    plan: dict | None
    feedback: str
    events: list[EventOutput]
    reviews: list[ReviewOutput]
    created_at: datetime
    updated_at: datetime
