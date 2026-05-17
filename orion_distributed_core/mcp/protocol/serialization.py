"""JSON serialization for MCP semantic messages and events."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def _default(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Not JSON serializable: {type(obj)}")


def serialize_model(model: BaseModel) -> bytes:
    return json.dumps(model.model_dump(mode="json"), default=_default).encode("utf-8")


def deserialize_model(data: bytes, cls: Type[T]) -> T:
    raw = json.loads(data.decode("utf-8"))
    return cls.model_validate(raw)


def serialize_dict(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload, default=_default).encode("utf-8")


def deserialize_dict(data: bytes) -> Dict[str, Any]:
    return json.loads(data.decode("utf-8"))
