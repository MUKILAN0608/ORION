# ORION Scripts

## Start here (daily use)

| Script | Purpose |
|--------|---------|
| [start_orion_web.sh](./start_orion_web.sh) | **Main entry** — API + React UI |
| [start_orion_with_kafka.sh](./start_orion_with_kafka.sh) | Same with Kafka env preset |
| [install-expansion-deps.sh](./install-expansion-deps.sh) | Optional expansion packages |

Wrappers at `scripts/` root still work for moved scripts (`start_kafka.sh`, `docker-up.sh`, `dev-backend.sh`, etc.).

## Directory layout

```
scripts/
├── start_orion_web.sh      # Primary dev launcher
├── start_orion_with_kafka.sh
├── verify-orion-stack.sh
├── verify_distributed.sh
├── verify_neo4j.py
├── verify_production_pipeline.py
├── install-expansion-deps.sh
├── kafka/                  # Kafka broker + topics + workers
├── docker/                 # Docker compose stack helpers
├── dev/                    # Backend / frontend dev shells
└── tools/                  # Build, export, domain tooling, reports
```

## Kafka (`kafka/`)

| Script | Purpose |
|--------|---------|
| `start_kafka.sh` | Start KRaft + Kafka UI (Docker) |
| `init_kafka_topics.py` | Pre-create ORION topics |
| `reset_kafka_consumer_groups.sh` | Fix stuck consumer groups |
| `kafka_workflow_worker.py` | Standalone workflow consumer |

Compose file: `docker/compose/docker-compose.kafka.yml` (symlink at repo root).

## Docker (`docker/`)

| Script | Purpose |
|--------|---------|
| `docker-up.sh` | Full Docker stack |
| `docker-rebuild-backend.sh` | Rebuild API image |
| `docker-restart-frontend.sh` | Fix frontend container |
| `_docker.sh` | Shared docker helpers (source from other scripts) |

## Tools (`tools/`)

Build agents, domain taxonomies, architecture SVGs, live reports, chapter figures.

Examples:

```bash
python3 scripts/tools/build_architecture_svg.py      # → docs/architecture/*.svg
python3 scripts/tools/generate_chapter5_figures.py     # → docs/figures/paper/*.png
python3 scripts/tools/run_orion_live_report.py
```

## Tests moved from repo root

Integration tests: [../tests/e2e/](../tests/e2e/)
