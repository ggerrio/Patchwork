import uuid
from datetime import datetime

from apps.api.models import IncidentStatus
from pydantic import BaseModel, ConfigDict, Field


class IncidentCreateRequest(BaseModel):
    repo_owner: str = Field(..., min_length=1, max_length=255)
    repo_name: str = Field(..., min_length=1, max_length=255)
    base_branch: str = Field(default="main", min_length=1, max_length=100)
    error_type: str = Field(..., min_length=1, max_length=255)
    error_message: str = Field(..., min_length=1)
    stack_trace: str = Field(..., min_length=1)
    file_path: str | None = None
    line_number: int | None = Field(default=None, ge=1)


class IncidentCreateResponse(BaseModel):
    id: uuid.UUID | None = None
    fingerprint: str
    status: str
    deduplicated: bool
    message: str


class AgentTraceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    incident_id: uuid.UUID
    step_name: str
    thought_summary: str
    tool_output: str | None
    tokens_used: int
    latency_ms: int
    created_at: datetime


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    fingerprint: str
    repo_owner: str
    repo_name: str
    base_branch: str
    error_type: str
    error_message: str
    stack_trace: str
    status: IncidentStatus
    proposed_diff: str | None
    patch_explanation: str | None
    pr_url: str | None
    retry_count: int
    total_tokens: int
    created_at: datetime
    updated_at: datetime


class IncidentDetailResponse(IncidentResponse):
    traces: list[AgentTraceResponse] = Field(default_factory=list)


class IncidentListResponse(BaseModel):
    items: list[IncidentResponse]
    total: int
    limit: int
    offset: int


class IncidentRejectRequest(BaseModel):
    reason: str = Field(..., min_length=1, max_length=2000)


class ApprovalActionResponse(BaseModel):
    id: uuid.UUID
    status: IncidentStatus
    pr_url: str | None = None
    message: str
