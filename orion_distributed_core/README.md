# ORION Distributed Core

Modular **MCP coordination** and **Kafka semantic streaming** for ORION — extends LangGraph, QIPSR, vNext, memory, and retrieval without replacing them.

## Architecture

```
orion_distributed_core/
├── mcp/              # Semantic messages, agent contracts, coordinator, WebSockets
├── kafka/            # Event bus (in-memory or Kafka), producers, consumers, DLQ
├── integrations/     # LangGraph, vNext, QIPSR, memory, retrieval bridges
├── telemetry/        # OpenTelemetry hooks
└── bootstrap.py      # FastAPI startup/shutdown
```

## What is “real” vs dev fallback?

| Component | Dev default | Production “real” mode |
|-----------|-------------|----------------------|
| **Kafka** | In-memory deque (no broker) | **aiokafka** async producer + consumer group, topic auto-create, gzip, acks=all, DLQ topics |
| **MCP** | Always on when distributed enabled | **JSON-RPC 2.0** MCP server: `initialize`, `tools/list`, `tools/call`, `resources/*`, `prompts/list` |

## Quick start

**Default:** in-memory event bus (no Kafka broker required). MCP server still works.

```bash
export ORION_DISTRIBUTED_ENABLED=true
export ORION_KAFKA_ENABLED=false
uvicorn api.main:app --reload
```

**Real Kafka (aiokafka):**

```bash
export ORION_DISTRIBUTED_ENABLED=true
export ORION_KAFKA_ENABLED=true
export ORION_KAFKA_BOOTSTRAP=localhost:9092
export ORION_KAFKA_USE_AIOKAFKA=true
pip install aiokafka
uvicorn api.main:app --reload
```

**Real MCP (HTTP JSON-RPC):**

```bash
curl -s http://localhost:8000/api/mcp/ | jq
curl -s -X POST http://localhost:8000/api/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_DISTRIBUTED_ENABLED` | `true` | Enable MCP + event emission on vNext runs |
| `ORION_KAFKA_ENABLED` | `false` | Use Kafka producer (requires bootstrap) |
| `ORION_KAFKA_BOOTSTRAP` | — | Broker list, e.g. `localhost:9092` |
| `ORION_KAFKA_CONSUMER_GROUP` | `orion-distributed` | Consumer group id |
| `ORION_DISTRIBUTED_WS` | `true` | WebSocket streaming endpoints |
| `ORION_OTEL_ENABLED` | `true` | OpenTelemetry init on startup |
| `ORION_REDIS_STREAMS_ENABLED` | `false` | Optional Redis Streams mirror |

## Distributed Swarm Intelligence

Hierarchical multi-agent coordination (`orion_distributed_core/swarm/`):

- **Queen → cluster leads → specialists** with dynamic spawning
- **Semantic voting** and collaborative reasoning merge
- **Kafka topics:** `orion.swarm.coordination`, `orion.swarm.tasks`, `orion.swarm.votes`
- **Optional workers:** Celery (`ORION_SWARM_USE_CELERY`) and Ray (`ORION_SWARM_USE_RAY`)

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_SWARM_ENABLED` | `true` | Master swarm switch |
| `ORION_SWARM_AUTO_ON_VNEXT` | `false` | Run swarm evidence pass inside vNext |
| `ORION_SWARM_MAX_PARALLEL` | `8` | Async scheduler concurrency |
| `ORION_SWARM_USE_CELERY` | `false` | Offload tasks to Celery+Redis |
| `ORION_SWARM_USE_RAY` | `false` | Offload tasks to Ray cluster |

**API:** `/api/swarm/health`, `/api/swarm/workflows/start`, `/api/swarm/clusters`, `/api/swarm/agents/spawn`

**MCP tools:** `orion.swarm.execute`, `orion.swarm.decompose`

## Kafka topics

- `orion.semantic.events`
- `orion.agent.outputs`
- `orion.memory.updates`
- `orion.graph.events`
- `orion.telemetry`
- `orion.paper.ingestion`
- `orion.novelty.analysis`
- `orion.workflow.execution`
- `orion.quantum_nlp.states`
- `orion.swarm.coordination`
- `orion.swarm.tasks`
- `orion.swarm.votes`

## API

| Endpoint | Description |
|----------|-------------|
| `GET /api/distributed/health` | Bus backend (`memory` / `aiokafka`), DLQ, MCP tool count |
| `POST /api/distributed/workflows/start` | Start MCP workflow |
| `POST /api/distributed/agents/invoke` | Invoke registered MCP agent |
| `GET /api/distributed/workflows/{id}/events` | Replay events |
| `WS /api/distributed/ws/{workflow_id}` | Live orchestration stream |
| `GET /api/mcp/` | MCP server info |
| `POST /api/mcp` | JSON-RPC 2.0 MCP (`tools/call`, `initialize`, …) |
| `GET /api/mcp/tools` | List ORION scientific tools |
| `POST /api/mcp/tools/{name}/call` | Direct tool invocation |

### MCP tools (registered on ORION agents)

- `orion.gap_discovery`
- `orion.research_planner`
- `orion.literature_retrieval`
- `orion.qipsr_analysis`
- `orion.vnext_pipeline`
- `orion.memory_retrieve`

vNext runs automatically attach `result.distributed.workflow_id` when distributed mode is on.

## LangGraph

`attach_mcp_to_qipsr_graph()` wraps QIPSR LangGraph nodes to emit semantic transition events. Called on API startup via `startup_distributed()`.

## Agent contracts

All distributed agents implement:

- `async invoke(message) -> SemanticMessage`
- `async process(payload) -> dict`
- `async stream(message) -> AsyncIterator[str]`
- `serialize_state()` / `load_state(snapshot)`

Use `CallableAgentContract` to wrap existing sync/async handlers without modifying agent modules.

## Design principles

1. **Extend, don't replace** — vNext/LangGraph logic unchanged; events and contracts wrap execution.
2. **In-memory first** — full dev/test path without Kafka.
3. **Replayable** — in-memory deque per topic; Kafka replay via consumer offset.
4. **Uncertainty-aware** — `uncertainty` on every `SemanticMessage` / `SemanticEvent`.
