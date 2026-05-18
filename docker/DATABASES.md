# ORION storage & databases

ORION uses **several storage layers** — not a single SQL database. This document maps what runs where.

**Unified API:** `orion_memory/` — professional facade over all tiers. See [`orion_memory/README.md`](../orion_memory/README.md) and `GET /api/memory/architecture`.

## Quick reference

| Store | Type | Docker service | Host port | Required? |
|-------|------|----------------|-----------|-----------|
| **Redis** | In-memory + persistence | `redis` | 6379 | **Yes** (ADSM + HGFC quarantine) |
| **Pinecone** | Cloud vector DB | — (SaaS) | — | **Yes** for long-term research memory |
| **Kafka** | Event log / bus | `kafka` | 9092 | Optional (distributed events) |
| **Neo4j** | Graph DB | Aura cloud **or** `neo4j` (profile `local-neo4j`) | Aura / 7474, 7687 | Optional (durable scientific + temporal graphs) |
| **FAISS** | Local vector index (file) | backend volume | — | Optional (ADSM episodes + HGFC collision) |
| **ChromaDB** | Local vector DB (dir) | backend volume | — | Optional (ADSM L1 layer) |
| **NetworkX** | In-process graph | backend RAM | — | Always (HGFC default graph) |
| **diskcache** | HTTP literature cache (files) | backend volume | — | Automatic |

## By subsystem

### 1. Long-term research memory (all users)

| Component | Technology | Env |
|-----------|------------|-----|
| Validated research cycles | **Pinecone** | `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `PINECONE_NAMESPACE` |
| Embedding model | sentence-transformers / Gemini | `ORION_EMBEDDING_MODEL` |

Pinecone is **cloud-hosted** — not in Docker. API key must be in `.env`.

### 2. ADSM — Advanced Distributed Semantic Memory

| Layer | Technology | Env |
|-------|------------|-----|
| Episodic index, swarm shared state, replay | **Redis** | `ORION_REDIS_URL`, `ORION_SEMMEM_REDIS=true` |
| Episode vectors (L1) | **Pinecone** + optional **FAISS** | `ORION_SEMMEM_PINECONE`, `ORION_SEMMEM_FAISS` |
| Optional L1 shard | **ChromaDB** | `ORION_SEMMEM_CHROMA`, `ORION_SEMMEM_CHROMA_PATH` |
| Temporal episode graph | **NetworkX** + optional **Neo4j** | `ORION_SEMMEM_NEO4J`, `ORION_NEO4J_*` |
| Events | **Kafka** | `ORION_KAFKA_*` |

### 3. HGFC — Hybrid Graph-Centric Cognition

| Layer | Technology | Env |
|-------|------------|-----|
| Novelty quarantine | **Redis** | `ORION_REDIS_URL` (same Redis as ADSM) |
| Scientific cognition graph | **NetworkX** (default) + optional **Neo4j** | `ORION_HGFC_NEO4J`, `ORION_NEO4J_*` |
| Novelty collision index | **FAISS** (in-process) | `ORION_HGFC_FAISS_COLLISION` |
| Hybrid retrieval vectors | **Pinecone** + ADSM | via `memmory/vector_store.py` |

Generated novelty is **never** written to Pinecone shared index until explicitly validated.

### 4. Distributed orchestration

| Component | Technology | Env |
|-----------|------------|-----|
| Workflow / swarm / semantic events | **Kafka** | `ORION_KAFKA_BOOTSTRAP` |

In Docker: `ORION_KAFKA_BOOTSTRAP=kafka:9092`  
On host uvicorn: `ORION_KAFKA_BOOTSTRAP=127.0.0.1:9092` or `ORION_KAFKA_ENABLED=false`

## Neo4j Aura (recommended cloud)

Set in `.env` (used by ADSM + HGFC):

```bash
ORION_NEO4J_URI=neo4j+s://YOUR_INSTANCE.databases.neo4j.io
ORION_NEO4J_USER=your-instance-id
ORION_NEO4J_PASSWORD=your-password
ORION_SEMMEM_NEO4J=true
ORION_HGFC_NEO4J=true
```

Test connectivity:

```bash
python3 -c "
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv
load_dotenv()
d = GraphDatabase.driver(
    os.environ['ORION_NEO4J_URI'],
    auth=(os.environ['ORION_NEO4J_USER'], os.environ['ORION_NEO4J_PASSWORD']),
)
d.verify_connectivity()
print('Neo4j Aura OK')
d.close()
"
```

Docker does **not** start a local Neo4j container when using Aura. For local Neo4j only:

```bash
docker-compose --profile local-neo4j up -d neo4j
```

## Docker Compose URLs (inside `orion-backend`)

```bash
ORION_REDIS_URL=redis://redis:6379/0
ORION_KAFKA_BOOTSTRAP=kafka:9092
ORION_NEO4J_URI=bolt://neo4j:7687
ORION_NEO4J_USER=neo4j
ORION_NEO4J_PASSWORD=orion-neo4j-dev
ORION_SEMMEM_CHROMA_PATH=/data/orion/chroma
ORION_SEMMEM_FAISS_PATH=/data/orion/faiss/semmem.npz
```

## Host development URLs

```bash
ORION_REDIS_URL=redis://localhost:6379/0
ORION_KAFKA_BOOTSTRAP=127.0.0.1:9092
ORION_NEO4J_URI=bolt://localhost:7687
ORION_SEMMEM_CHROMA_PATH=.orion_chroma
ORION_SEMMEM_FAISS_PATH=.orion_semmem_faiss.npz
```

## Health checks

```bash
curl -s http://localhost:8000/api/memory/health      # ADSM
curl -s http://localhost:8000/api/cognition/health  # HGFC
curl -s http://localhost:8000/api/distributed/health  # Kafka / distributed
```

Neo4j Browser: http://localhost:7474 (when Neo4j service is enabled)
