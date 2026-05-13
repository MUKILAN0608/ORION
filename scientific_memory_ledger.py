from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from typing import Any, Dict, List

_LOCK = threading.Lock()


def _ledger_path() -> str:
    base = os.getenv("ORION_SCIENTIFIC_MEMORY_DIR", "").strip()
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".cache", "orion", "memory")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "contradiction_ledger.jsonl")


def topic_fingerprint(topic: str) -> str:
    return hashlib.sha256((topic or "").strip().lower().encode("utf-8", errors="replace")).hexdigest()[:20]


def append_contradiction_event(topic: str, payload: Dict[str, Any]) -> None:
    """Append-only contradiction memory for cross-run learning (local JSONL)."""
    record = {
        "ts": time.time(),
        "topic_fp": topic_fingerprint(topic),
        "payload": payload,
    }
    try:
        with _LOCK:
            with open(_ledger_path(), "a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=True) + "\n")
    except Exception:
        return


def load_recent_contradictions(topic: str, limit: int = 8) -> List[Dict[str, Any]]:
    fp = topic_fingerprint(topic)
    path = _ledger_path()
    rows: List[Dict[str, Any]] = []
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if obj.get("topic_fp") == fp:
                    rows.append(obj)
    except Exception:
        return []
    return rows[-limit:]
