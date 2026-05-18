# ORION HGFC — Hybrid Graph-Centric Federated Semantic Cognition

Production-grade graph-native scientific memory with **probabilistic novelty governance**, **federated semantic isolation**, and **advanced hybrid retrieval**.

## Architecture

| Layer | Responsibility | Components |
|-------|----------------|------------|
| L1 Vector | Fast semantic neighborhood | Pinecone, ADSM, parallel async fetch |
| L2 Graph | Topology-aware reasoning | NetworkX, optional Neo4j, GraphRAG, bridge discovery |
| L3 Governance | Originality preservation | sentence-transformers fingerprints, FAISS collision index, tiered verdicts |
| L4 Temporal | Innovation trajectories | Half-life decay, convergence analytics |
| L5 Swarm | Ephemeral coordination | Redis TTL working memory |

## Governance tiers

| Tier | Meaning |
|------|---------|
| `accept` | Novelty within originality thresholds |
| `monitor` | Accepted but elevated collision — watch subsequent passes |
| `diverge` | Force semantic divergence before synthesis |
| `explore_sparse` | Reject + sparse topology / bridge exploration |
| `reject` | Recursive collapse or critical collision |

## Enable

```bash
ORION_HGFC_ENABLED=true
ORION_HGFC_COLLISION_THRESHOLD=0.72
ORION_HGFC_USE_TRANSFORMERS=true
ORION_HGFC_FAISS_COLLISION=true
ORION_HGFC_TELEMETRY=true
ORION_REDIS_URL=redis://localhost:6379/0
```

## API

- `GET /api/cognition/health` — SRE readiness
- `GET /api/cognition/metrics` — operational counters
- `GET /api/cognition/graph/topology` — graph analytics + bridges
- `POST /api/cognition/retrieve` — hybrid retrieval
- `POST /api/cognition/govern-novelty` — full governance pipeline
- `POST /api/cognition/novelty/validate` — explicit validation gate
- `GET /api/cognition/analytics/{user_id}` — field saturation & convergence

## MCP

- `orion.hgfc.govern_novelty`
- `orion.hgfc.hybrid_retrieve`

## Package layout

```
orion_semantic_cognition/
├── engine.py           # Orchestrator
├── retrieval/          # Hybrid retriever + reranking
├── graph/              # Scientific graph, topology, GraphRAG
├── novelty/            # Fingerprints, governance, collision index
├── federation/         # Namespaces, quarantine
├── temporal/           # Evolution & decay
├── swarm/              # Ephemeral working memory
├── analytics.py        # Field dashboards
├── telemetry.py        # Metrics + OTEL hooks
└── embeddings.py       # sentence-transformers + fallback
```
