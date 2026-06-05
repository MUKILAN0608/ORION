# ORION Documentation

Central index for architecture, methodology, guides, and figures.

## Quick links

| Need | Document |
|------|----------|
| **Run the system** | [guides/FULL_WORKFLOW.md](./guides/FULL_WORKFLOW.md) |
| **Paper methodology (text)** | [methodology/PAPER_METHODOLOGY.md](./methodology/PAPER_METHODOLOGY.md) |
| **Full methods spec** | [methodology/METHODOLOGY.md](./methodology/METHODOLOGY.md) |
| **System architecture (SVG)** | [architecture/ORION_ARCHITECTURE.svg](./architecture/ORION_ARCHITECTURE.svg) |
| **Full workflow diagram (PNG)** | [architecture/orion-full-workflow-diagram.png](./architecture/orion-full-workflow-diagram.png) |
| **Methodology diagram (PNG)** | [methodology/orion-methodology-diagram.png](./methodology/orion-methodology-diagram.png) |
| **Databases & storage** | [../docker/DATABASES.md](../docker/DATABASES.md) |

## Directory layout

```
docs/
├── README.md                 ← you are here
├── architecture/             System design, workflow diagrams, SVG
├── methodology/              Scientific methods, paper-ready text
├── guides/                   How to run, operate, reproduce
└── figures/
    ├── paper/                Chapter / evaluation figures
    └── generated/            Auto-generated exports (optional)
```

## Subsystem READMEs (in code packages)

| Package | Path |
|---------|------|
| Distributed core (Kafka, MCP, swarm) | [orion_distributed_core/README.md](../orion_distributed_core/README.md) |
| HGFC cognition | [orion_semantic_cognition/README.md](../orion_semantic_cognition/README.md) |
| Unified memory (L0–L4) | [orion_memory/README.md](../orion_memory/README.md) |
| Expansion layer | [orion_expansion/README.md](../orion_expansion/README.md) |
| QIPSR semantic engine | [semantic_engine/README.md](../semantic_engine/README.md) |
