from __future__ import annotations

import hashlib
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict


def _safe_user_scope(user_id: str) -> str:
    cleaned = "".join(ch for ch in (user_id or "").strip().lower() if ch.isalnum() or ch in {"-", "_"})
    return cleaned[:48] or "report-user"


def build_report_id(topic: str, user_id: str = "", workflow_id: str = "") -> str:
    if str(workflow_id or "").strip():
        return str(workflow_id).strip()
    seed = f"{topic}|{user_id}|{time.time_ns()}|{uuid.uuid4().hex}"
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:20]
    return f"report-{digest}"


@dataclass
class ReportRuntime:
    report_id: str
    user_scope: str
    topic_anchor: str
    workflow_id: str = ""
    stage_cache: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    advisory_memory: Dict[str, Any] = field(default_factory=dict)
    stage_handoffs: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    visibility_policy: Dict[str, Any] = field(
        default_factory=lambda: {
            "validators_silent": True,
            "publish_internal_governance": False,
            "memory_window": "report_window",
        }
    )
    created_at_ms: int = field(default_factory=lambda: int(time.time() * 1000))

    @property
    def active_workflow_id(self) -> str:
        return self.workflow_id or self.report_id

    def get_cache(self, cache_name: str) -> Dict[str, Any]:
        return self.stage_cache.setdefault(cache_name, {})

    def remember_stage(self, stage_name: str, payload: Dict[str, Any]) -> None:
        self.stage_handoffs[stage_name] = dict(payload or {})


def create_report_runtime(topic: str, user_id: str = "", workflow_id: str = "") -> ReportRuntime:
    return ReportRuntime(
        report_id=build_report_id(topic, user_id=user_id, workflow_id=workflow_id),
        workflow_id=str(workflow_id or "").strip(),
        user_scope=_safe_user_scope(user_id),
        topic_anchor=str(topic or "").strip()[:240],
    )
