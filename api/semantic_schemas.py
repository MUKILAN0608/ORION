from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SemanticAnalyzeRequest(BaseModel):
    query: str = Field(..., min_length=1)
    context: str = ""
    candidates: List[str] = Field(default_factory=list)


class SemanticRetrieveRequest(BaseModel):
    query: str = Field(..., min_length=1)
    documents: List[Dict[str, Any]] = Field(default_factory=list)


class SemanticTopologyRequest(BaseModel):
    query: str = Field(..., min_length=1)
    texts: List[str] = Field(default_factory=list)


class SemanticUncertaintyRequest(BaseModel):
    text: str = Field(..., min_length=1)


class SemanticDependenciesRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1)
    source_index: int = 0
