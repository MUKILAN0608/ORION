"""Graph schema constants for ORION scientific cognition."""

from __future__ import annotations

from orion_semantic_cognition.models import GraphNodeKind, GraphRelKind

NODE_KINDS = tuple(k.value for k in GraphNodeKind)
REL_KINDS = tuple(r.value for r in GraphRelKind)

CYPHER_MERGE_NODE = """
MERGE (n:OrionScientificNode {id: $id})
SET n.kind = $kind, n.label = $label, n.props = $props, n.updated = timestamp()
"""

CYPHER_MERGE_REL = """
MATCH (a:OrionScientificNode {id: $src})
MATCH (b:OrionScientificNode {id: $dst})
MERGE (a)-[r:ORION_REL {type: $rel}]->(b)
SET r.weight = $weight, r.props = $props, r.updated = timestamp()
"""
