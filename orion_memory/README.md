# ORION Professional Memory (OPM)

Unified facade over all ORION memory systems — one API, five tiers, governance built in.

## Tier model

| Tier | ID | Technology | Purpose |
|------|-----|------------|---------|
| **L0** | `L0_validated_scientific` | Pinecone | Shared long-term **validated** research vectors |
| **L1** | `L1_episodic_distributed` | Redis, FAISS, Chroma | Per-workflow episodes, replay, swarm shared |
| **L2** | `L2_graph_cognition` | NetworkX + Neo4j Aura | Scientific graph, hybrid retrieval |
| **L3** | `L3_novelty_quarantine` | Redis + FAISS | Generated novelty — **never auto L0** |
| **L4** | `L4_swarm_ephemeral` | Redis TTL | Temporary swarm coordination |

## Python API

```python
from orion_memory.integration import (
    professional_retrieve_context,
    professional_store_cycle,
    professional_memory_health,
)

result = await professional_retrieve_context(topic="...", user_id="u", workflow_id="wf")
await professional_store_cycle(topic="...", workflow_id="wf", report="...", plan="...", evaluation={})
health = await professional_memory_health()
```

## HTTP API

| Endpoint | Description |
|----------|-------------|
| `GET /api/memory/architecture` | Tier diagram and governance rules |
| `GET /api/memory/health` | Full-stack memory health |
| `POST /api/memory/retrieve` | L0 → HGFC/ADSM professional retrieve |
| `POST /api/memory/store` | L0 + L1 validated store |
| `GET /api/memory/replay/{id}` | ADSM replay snapshot |

## Configuration

```bash
ORION_UNIFIED_MEMORY_ENABLED=true
ORION_MEMORY_PROFESSIONAL_HEADERS=true
ORION_MEMORY_RETRIEVE_TOP_K=4
ORION_HGFC_ENABLED=true
ORION_SEMANTIC_MEMORY_ENABLED=true
```

See also: [`docker/DATABASES.md`](../docker/DATABASES.md)
