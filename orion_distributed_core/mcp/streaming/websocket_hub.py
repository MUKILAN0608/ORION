"""WebSocket hub for live orchestration updates."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Dict, Set

from fastapi import WebSocket

from orion_distributed_core.mcp.protocol.schemas import SemanticEvent

logger = logging.getLogger("orion.mcp.websocket")


class WorkflowStreamHub:
    """Broadcast semantic events to subscribed WebSocket clients."""

    _instance: "WorkflowStreamHub | None" = None

    def __init__(self) -> None:
        self._connections: Dict[str, Set[WebSocket]] = {}
        self._global: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    @classmethod
    def get(cls) -> "WorkflowStreamHub":
        if cls._instance is None:
            cls._instance = WorkflowStreamHub()
        return cls._instance

    async def connect(self, websocket: WebSocket, workflow_id: str = "*") -> None:
        await websocket.accept()
        async with self._lock:
            if workflow_id == "*":
                self._global.add(websocket)
            else:
                self._connections.setdefault(workflow_id, set()).add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._global.discard(websocket)
            for conns in self._connections.values():
                conns.discard(websocket)

    async def broadcast(self, event: SemanticEvent) -> None:
        payload = json.dumps(event.model_dump(mode="json"), default=str)
        async with self._lock:
            targets = set(self._global)
            targets.update(self._connections.get(event.workflow_id, set()))
            targets.update(self._connections.get("*", set()))
        dead: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(ws)

    async def broadcast_dict(self, data: Dict[str, Any]) -> None:
        payload = json.dumps(data, default=str)
        async with self._lock:
            targets = set(self._global)
            for conns in self._connections.values():
                targets.update(conns)
        for ws in targets:
            try:
                await ws.send_text(payload)
            except Exception:
                pass
