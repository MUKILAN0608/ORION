from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from orion_stage_logging import STAGE_CATALOG


def initialize_execution_lineage() -> Dict[str, Any]:
    stages: Dict[str, Dict[str, Any]] = {}
    for step_no, meta in sorted(STAGE_CATALOG.items()):
        key = str(meta.get("key") or f"stage_{step_no}")
        stages[key] = {
            "step_no": step_no,
            "key": key,
            "title": str(meta.get("title") or key.replace("_", " ").title()),
            "purpose": str(meta.get("purpose") or ""),
            "status": "pending",
            "attempts": 0,
            "started_at": None,
            "completed_at": None,
            "elapsed_seconds": None,
            "details": {},
            "metrics": {},
            "checkpoints": [],
            "phase_transitions": [],
            "validator_lineage": [],
            "rollback_checkpoints": [],
            "contamination_events": [],
            "ontology_transitions": [],
            "methodology_evolution": [],
            "retrieval_lineage": [],
        }
    return {
        "schema_version": "orion_execution_lineage_v1",
        "created_at": round(time.time(), 3),
        "active_stage_key": "",
        "events": [],
        "stages": stages,
    }


def _stage_key(lineage: Optional[Dict[str, Any]], step_no: int, name: str) -> str:
    stages = ((lineage or {}).get("stages") or {}) if isinstance(lineage, dict) else {}
    if name and name in stages:
        return name
    meta = STAGE_CATALOG.get(step_no) or {}
    key = str(meta.get("key") or name or f"stage_{step_no}")
    return key


def _ensure_stage(lineage: Dict[str, Any], step_no: int, name: str) -> Dict[str, Any]:
    stages = lineage.setdefault("stages", {})
    key = _stage_key(lineage, step_no, name)
    if key not in stages:
        meta = STAGE_CATALOG.get(step_no) or {}
        stages[key] = {
            "step_no": step_no,
            "key": key,
            "title": str(meta.get("title") or key.replace("_", " ").title()),
            "purpose": str(meta.get("purpose") or ""),
            "status": "pending",
            "attempts": 0,
            "started_at": None,
            "completed_at": None,
            "elapsed_seconds": None,
            "details": {},
            "metrics": {},
            "checkpoints": [],
            "phase_transitions": [],
            "validator_lineage": [],
            "rollback_checkpoints": [],
            "contamination_events": [],
            "ontology_transitions": [],
            "methodology_evolution": [],
            "retrieval_lineage": [],
        }
    return stages[key]


def mark_stage_started(
    lineage: Dict[str, Any],
    step_no: int,
    name: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    entry = _ensure_stage(lineage, step_no, name)
    now = round(time.time(), 3)
    entry["status"] = "in_progress"
    entry["attempts"] = int(entry.get("attempts") or 0) + 1
    entry["started_at"] = now
    entry["completed_at"] = None
    entry["elapsed_seconds"] = None
    if details:
        entry["details"] = {**(entry.get("details") or {}), **details}
    lineage["active_stage_key"] = str(entry.get("key") or "")
    lineage.setdefault("events", []).append(
        {
            "ts": now,
            "kind": "stage_started",
            "step_no": step_no,
            "stage_key": entry.get("key"),
            "details": details or {},
        }
    )


def append_stage_note(
    lineage: Dict[str, Any],
    step_no: int,
    name: str,
    note_type: str,
    message: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    entry = _ensure_stage(lineage, step_no, name)
    now = round(time.time(), 3)
    payload = {"ts": now, "type": note_type, "message": str(message or "")[:500], "details": details or {}}
    bucket = {
        "checkpoint": "checkpoints",
        "phase_transition": "phase_transitions",
        "validator": "validator_lineage",
        "rollback": "rollback_checkpoints",
        "contamination": "contamination_events",
        "ontology": "ontology_transitions",
        "methodology": "methodology_evolution",
        "retrieval": "retrieval_lineage",
    }.get(note_type, "checkpoints")
    entry.setdefault(bucket, []).append(payload)
    lineage.setdefault("events", []).append(
        {
            "ts": now,
            "kind": note_type,
            "step_no": step_no,
            "stage_key": entry.get("key"),
            "message": payload["message"],
            "details": details or {},
        }
    )


def mark_stage_completed(
    lineage: Dict[str, Any],
    step_no: int,
    name: str,
    *,
    started: Optional[float] = None,
    metrics: Optional[Dict[str, Any]] = None,
) -> None:
    entry = _ensure_stage(lineage, step_no, name)
    now = round(time.time(), 3)
    entry["status"] = "completed"
    entry["completed_at"] = now
    if started is not None:
        try:
            entry["elapsed_seconds"] = round(max(0.0, time.perf_counter() - float(started)), 4)
        except Exception:
            entry["elapsed_seconds"] = entry.get("elapsed_seconds")
    if metrics:
        entry["metrics"] = {**(entry.get("metrics") or {}), **metrics}
    if lineage.get("active_stage_key") == entry.get("key"):
        lineage["active_stage_key"] = ""
    lineage.setdefault("events", []).append(
        {
            "ts": now,
            "kind": "stage_completed",
            "step_no": step_no,
            "stage_key": entry.get("key"),
            "metrics": metrics or {},
        }
    )


def mark_stage_failed(
    lineage: Dict[str, Any],
    step_no: int,
    name: str,
    error: str,
    *,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    entry = _ensure_stage(lineage, step_no, name)
    now = round(time.time(), 3)
    entry["status"] = "failed"
    entry["completed_at"] = now
    entry["error"] = str(error or "")[:1200]
    if details:
        entry["details"] = {**(entry.get("details") or {}), **details}
    if lineage.get("active_stage_key") == entry.get("key"):
        lineage["active_stage_key"] = ""
    lineage.setdefault("events", []).append(
        {
            "ts": now,
            "kind": "stage_failed",
            "step_no": step_no,
            "stage_key": entry.get("key"),
            "error": entry["error"],
            "details": details or {},
        }
    )


def active_stage_key(lineage: Optional[Dict[str, Any]]) -> str:
    if not isinstance(lineage, dict):
        return ""
    return str(lineage.get("active_stage_key") or "")


def publication_safe_lineage_summary(lineage: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not isinstance(lineage, dict):
        return {"completed": 0, "failed": 0, "in_progress": 0, "stage_status": []}
    stages = list(((lineage.get("stages") or {}).values()))
    summary = []
    completed = 0
    failed = 0
    in_progress = 0
    for row in sorted(stages, key=lambda x: int(x.get("step_no") or 0)):
        status = str(row.get("status") or "pending")
        if status == "completed":
            completed += 1
        elif status == "failed":
            failed += 1
        elif status == "in_progress":
            in_progress += 1
        summary.append(
            {
                "step_no": int(row.get("step_no") or 0),
                "title": str(row.get("title") or ""),
                "status": status,
                "elapsed_seconds": row.get("elapsed_seconds"),
            }
        )
    return {
        "completed": completed,
        "failed": failed,
        "in_progress": in_progress,
        "stage_status": summary,
    }
