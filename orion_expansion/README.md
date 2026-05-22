# ORION Advanced Expansion Layer

Self-optimizing, graph-native, multimodal, production-scale scientific intelligence.

## Install all optional dependencies

```bash
bash scripts/install-expansion-deps.sh
```

Or manually:

```bash
pip install -r requirements.txt
pip install -r requirements-expansion.txt
```

Docker backend image includes both files automatically.

## Components

| # | Component | Backends |
|---|-----------|----------|
| 1 | Self-improving orchestration | Thompson bandit → Stable-Baselines3 PPO → Ray |
| 2 | Multimodal intelligence | PyMuPDF, Docling, LayoutParser, sentence-transformers |
| 3 | Observability | OpenTelemetry (OTLP/Jaeger), Prometheus, Kafka replay |
| 4 | Cloud deployment | Kubernetes, Helm, Terraform under `deploy/` |
| 5 | Domain swarms | 8 specialized ecosystems |
| 6 | Distributed analytics | sklearn KMeans → Dask → PySpark |
| 7 | Graph-native | HGFC GraphRAG, Neo4j citations, optional PyG |

## Configuration

```bash
ORION_EXPANSION_ENABLED=true
ORION_EXPANSION_AUTO_ON_VNEXT=true
ORION_EXPANSION_ANALYTICS_BACKEND=dask   # local | dask | spark
ORION_EXPANSION_OTEL=true
ORION_EXPANSION_PROMETHEUS=true
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
ORION_JAEGER_AGENT_HOST=localhost
```

## API

| Endpoint | Purpose |
|----------|---------|
| `GET /api/expansion/health` | Health + component status |
| `GET /api/expansion/capabilities` | Optional package probe |
| `GET /api/expansion/metrics` | Prometheus scrape |
| `POST /api/expansion/workflow/start` | RL orchestration + domain swarms |
| `POST /api/expansion/literature/analyze` | Analytics + GraphRAG |
| `GET /api/expansion/telemetry/replay/{id}` | Workflow replay |

## Verify

```bash
curl -s http://localhost:8000/api/expansion/capabilities | python3 -m json.tool
python3 -m unittest tests.test_expansion tests.test_expansion_capabilities -q
```

## Policy persistence

Orchestration learning state: `.orion_data/expansion/` (override with `ORION_EXPANSION_POLICY_DIR`).
