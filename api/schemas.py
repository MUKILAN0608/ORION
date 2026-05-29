from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


AgentMode = Literal["hybrid", "normal", "powerful"]


class VNextRunRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    constraints: str = ""
    goals: str = ""
    strict_domain_lock: bool = True
    agent_mode: AgentMode = "hybrid"
    selected_domains: List[str] = Field(default_factory=list)
    user_id: str = ""


class VNextRunResponse(BaseModel):
    status: Literal["ok", "error"] = "ok"
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    elapsed_seconds: Optional[float] = None


class VNextJobStartResponse(BaseModel):
    job_id: str
    status: Literal["queued", "running"] = "queued"
    topic: str = ""


class VNextJobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "running", "completed", "failed"]
    topic: str = ""
    progress_hint: str = ""
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    elapsed_seconds: Optional[float] = None


class BriefingChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    topic: str = ""
    context: Dict[str, Any] = Field(default_factory=dict)


class BriefingChatResponse(BaseModel):
    reply: str = ""
