"""MCP capability and tool/resource schema types."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MCPToolSchema(BaseModel):
    name: str
    description: str
    inputSchema: Dict[str, Any] = Field(default_factory=dict)


class MCPResourceSchema(BaseModel):
    uri: str
    name: str
    description: str = ""
    mimeType: str = "application/json"


class MCPPromptSchema(BaseModel):
    name: str
    description: str = ""
    arguments: List[Dict[str, Any]] = Field(default_factory=list)


class MCPToolResult(BaseModel):
    content: List[Dict[str, Any]]
    isError: bool = False


class MCPServerCapabilities(BaseModel):
    tools: Dict[str, bool] = Field(default_factory=lambda: {"listChanged": True})
    resources: Dict[str, bool] = Field(default_factory=lambda: {"subscribe": False, "listChanged": True})
    prompts: Dict[str, bool] = Field(default_factory=lambda: {"listChanged": False})
    logging: Dict[str, bool] = Field(default_factory=dict)
