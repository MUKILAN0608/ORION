# ORION System Diagram

**System:** ORION (Ontology-native Research Intelligence Orchestration Network)  
**Version:** ORION X / vNext  
**Companion:** [METHODOLOGY.md](./METHODOLOGY.md) — full methods specification  

## Publication figure (SVG)

For IEEE / Springer / ACM / Elsevier / Nature submissions, use the **vertical pipeline architecture figure**:

**[ORION_ARCHITECTURE.svg](./ORION_ARCHITECTURE.svg)** — **1920×~1000 px landscape** (computed layout, no overlaps, default for papers/slides):

- Top row (left → right): problem → governance → knowledge → literature → QIPSR/HGFC → memory  
- Center: multi-agent swarm (Queen + 4×3 swarm grid)  
- Bottom row: gap/novelty → discovery → trust → report → output  
- Footer: cross-cutting infrastructure strip  

**[ORION_ARCHITECTURE_PORTRAIT.svg](./ORION_ARCHITECTURE_PORTRAIT.svg)** — 680×2980 px portrait with full per-layer detail (optional supplement).

Regenerate both: `python3 scripts/tools/build_architecture_svg.py`

---

This document also provides **Mermaid** diagrams for GitHub, VS Code, and quick edits. All Mermaid blocks render in most markdown viewers.

---

## 1. System Overview (One Page)

ORION is a **validator-first** research orchestration platform: governance locks the mission **before** evidence is fetched; cognition and agents run **on** locked evidence; synthesis produces mission-native outputs; audits **fail closed** if contamination is detected.

```mermaid
flowchart LR
    subgraph IN["① Input"]
        TOPIC["Research topic\n+ constraints"]
    end

    subgraph GOV["② Governance\n(runs first)"]
        LOCK["Ontology lock\n+ 18-phase ledger\n+ immutability core"]
    end

    subgraph EV["③ Evidence"]
        LIT["Literature\norchestrator"]
        LEDGER["Evidence\nledger"]
    end

    subgraph COG["④ Cognition"]
        QIPSR["QIPSR"]
        HGFC["HGFC"]
        AGENTS["Scientific\nagents"]
    end

    subgraph SYN["⑤ Synthesis"]
        PLAN["Methodology\nblueprint"]
        REP["Publication\nreport"]
    end

    subgraph AUD["⑥ Audit\n(runs last)"]
        VAL["Validators +\ntrust gate"]
    end

    TOPIC --> LOCK
    LOCK --> LIT --> LEDGER
    LEDGER --> QIPSR --> HGFC --> AGENTS
    AGENTS --> PLAN --> REP
    REP --> VAL

    VAL -.->|halt on failure| LOCK
```

**Governing rule:** *Validator authority overrides generation.* Hard-fail → synthesis stops; no contaminated prose is emitted.

---

## 2. Layered Architecture

Six layers stack vertically. Data flows **down** through governance → evidence → cognition → synthesis, then **through** audit before delivery.

```mermaid
flowchart TB
    classDef layer fill:#f8f9fa,stroke:#333,stroke-width:2px
    classDef critical fill:#fff3cd,stroke:#856404,stroke-width:2px

    subgraph L0["INPUT LAYER"]
        T["Research topic + constraints\n(year window, power mode, providers)"]
    end

    subgraph L1["GOVERNANCE LAYER — always first"]
        OL["Mission ontology lock\n(registry key, immutable graph)"]
        DI["Domain immutability core\n(operational ecosystem > AI similarity)"]
        PL["18-phase execution ledger\n(non-bypassable phase order)"]
        PG["Pre-generation suppression gate"]
        OL --> DI --> PL --> PG
    end

    subgraph L2["EVIDENCE LAYER"]
        LO["Multi-provider literature orchestrator\narXiv · OpenAlex · S2 · CORE · cache"]
        ONF["Ontology-native filter\n+ ecosystem firewall"]
        EL["Evidence ledger\n(ranked refs → gap/novelty)"]
        QIPSR["QIPSR methodology clustering\n(interpretable labels)"]
        LO --> ONF --> EL --> QIPSR
    end

    subgraph L3["COGNITION LAYER"]
        HGFC["HGFC L1–L5\nvector · graph · governance · temporal · swarm"]
        SI["Scientific intelligence agents\ngoal · literature · gap · planner · experts"]
        GAP["Gap + novelty intelligence\n(evidence-grounded)"]
        HGFC --> SI --> GAP
    end

    subgraph L4["SYNTHESIS LAYER"]
        PLAN["Mission-native methodology blueprint\n(domain execution profiles)"]
        EVAL["Evaluation + reflection\n(benchmark firewall aligned)"]
        REP["Publication-grade report governor\n+ publication adapter"]
        PLAN --> EVAL --> REP
    end

    subgraph L5["AUDIT LAYER — always last"]
        SEC["Scientific execution core audit"]
        ZC["Zero-contamination audit\n(non-bypassable)"]
        TG["Trust / execution gate\n(final checklist)"]
        SEC --> ZC --> TG
    end

    T --> OL
    PG --> LO
    QIPSR --> HGFC
    GAP --> PLAN
    REP --> SEC
    TG --> OUT["Deliverable:\nreport · API payload · lineage"]

    class OL,DI,PL,PG critical
    class SEC,ZC,TG critical
```

### 2.1 Layer Responsibilities

| Layer | Role | Key modules |
|-------|------|-------------|
| Input | User mission and run constraints | API / CLI topic |
| Governance | Seal ontology; block contamination early | `orion_x_scientific_execution_core`, `orion_domain_immutability_core` |
| Evidence | Acquire and rank papers; structure intelligence | `integrations/literature/orchestrator`, `orion_evidence_ledger` |
| Cognition | Hybrid retrieval, agents, gap/novelty | `orion_semantic_cognition/`, `agents/`, `scientific_gap_intelligence` |
| Synthesis | Plans, benchmarks, reports | `orion_vnext_system`, report governors |
| Audit | Fail-closed validation | `trust_execution_gate`, `orion_x_zero_contamination` |

---

## 3. Twelve-Stage vNext Pipeline

User-visible orchestration. Each stage logs `[ORION STAGE nn/12]` and mirrors **execution lineage** for publication-safe summaries.

```mermaid
flowchart LR
    S1["1\nmission_and_routing\nLock ontology · agents · graph"]
    S2["2\nmemory_web_quantum\nLiterature · QIPSR · corpus"]
    S3["3\ncore_semantic_graph\nWeb · citations · graph intel"]
    S4["4\ngoal_and_literature\nGoals · literature digest"]
    S5["5\ngap_and_novelty\nGap dossier · novelty"]
    S6["6\ndomain_experts\nRouted specialist briefs"]
    S7["7\nfusion_and_hypotheses\nInterdisciplinary fusion"]
    S8["8\nplan_evaluate_reflect\nPlan · metrics · reflection"]
    S9["9\nintegrity_and_hallucination\nCouncil · integrity checks"]
    S10["10\nreport_and_governor\nFinal report · validators"]
    S11["11\npublication_agents\nReadiness · impact (optional)"]
    S12["12\nmemory_store\nPersist cycle · API payload"]

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10 --> S11 --> S12
```

**Entry point:** `orion_vnext_system.py` · **Telemetry:** `orion_stage_logging.py`, `orion_execution_lineage.py`

---

## 4. Eighteen-Phase Scientific Execution Core

Validator-visible contract. **Phases 0–11 must complete before literature retrieval (phase 12).** Skipped phases are rejected by the phase ledger.

```mermaid
flowchart TB
    subgraph PRE["Pre-retrieval locks (phases 0–11)"]
        P0["0 · Previous-failure memory"]
        P1["1 · Mission ontology lock"]
        P2["2 · Scientific domain lock"]
        P3["3 · Problem statement lock"]
        P4["4 · Scientific gap lock"]
        P5["5 · Methodology family lock"]
        P6["6 · Benchmark family lock"]
        P7["7 · Deployment family lock"]
        P8["8 · Operational environment lock"]
        P9["9 · Universal template purge"]
        P10["10 · Forbidden contamination elimination"]
        P11["11 · Retrieval whitelist activation"]
        P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10 --> P11
    end

    subgraph POST["Post-retrieval synthesis (phases 12–18)"]
        P12["12 · Literature retrieval"]
        P13["13 · Deep literature intelligence"]
        P14["14 · Problem-native methodology"]
        P15["15 · Benchmark generation"]
        P16["16 · Scientific writing"]
        P17["17 · Ontology-native clusters"]
        P18["18 · Validator audit"]
        P12 --> P13 --> P14 --> P15 --> P16 --> P17 --> P18
    end

    P11 -->|"assert_phases_before_literature_retrieval"| P12
```

**Enable:** `ORION_X_SCIENTIFIC_EXECUTION_CORE=true` · **Config:** `config/orion_x_scientific_execution_core.py`

---

## 5. Evidence → Claim Data Flow

Shows how ranked literature becomes **auditable** gap and novelty objects—not free-form LLM speculation.

```mermaid
flowchart TB
    TOPIC["Locked topic +\nontology_lock"]

    TOPIC --> REG["Domain registry\n1,000+ families · 35k surfaces"]
    REG --> LO

    LO["Literature orchestrator\noperational-first ranking"]
    LO --> SCORE["Composite score\n30% ontology · 20% authority\n… 8% semantic (last)"]
    SCORE --> ONF["Ontology-native filter"]
    ONF --> DEEP["Deep per-paper intelligence\n15+ structured fields"]
    DEEP --> EL["Evidence ledger\ncluster lineage per ref"]

    EL --> QIPSR["QIPSR clusters\ninterpretable labels only"]
    EL --> GAP["Gap dossier\nscientific_gap_lock"]
    EL --> NOV["Novelty assessment\ncollision-aware"]

    QIPSR --> AGENTS["Agents consume\nsame evidence objects"]
    GAP --> AGENTS
    NOV --> AGENTS

    AGENTS --> BLUE["Mission-native methodology\nblueprint"]
    AGENTS --> BENCH["Benchmark firewall\napproved metrics"]
    BLUE --> REPORT["Report sections"]
    BENCH --> REPORT

    REPORT --> AUDIT["Validators compare\nprose ↔ ledger ↔ locks"]
```

---

## 6. Cognition Stack (HGFC + QIPSR)

```mermaid
flowchart TB
    subgraph QIPSR["QIPSR — probabilistic semantic reasoning"]
        EMB["Embed title+abstract"]
        CLU["Methodology clusters"]
        LAB["Human-readable labels\n[Objective]+[Method]+[Function]"]
        EMB --> CLU --> LAB
    end

    subgraph HGFC["HGFC — hybrid graph-centric cognition"]
        L1["L1 Vector\nPinecone / ADSM"]
        L2["L2 Graph\nNetworkX / Neo4j · GraphRAG"]
        L3["L3 Governance\naccept → monitor → diverge → explore_sparse → reject"]
        L4["L4 Temporal\ninnovation half-life"]
        L5["L5 Swarm\nRedis coordination"]
        L1 --> L2 --> L3
        L4 --- L3
        L5 --- L3
    end

    EL2["Evidence ledger"] --> QIPSR
    EL2 --> HGFC
    HGFC --> RET["Hybrid retrieve +\nnovelty govern"]
    QIPSR --> AG2["Gap / novelty / planner agents"]
    RET --> AG2
```

**Note:** QIPSR does not claim quantum hardware cognition; PennyLane (optional) supports variational probabilistic encoding only.

---

## 7. Validator Stack (Fail-Closed)

Validators run **throughout** the pipeline; the trust gate is the final gate before emission.

```mermaid
flowchart TB
    GEN["LLM generation\n(plans, prose, reports)"]

    subgraph V["Validator authority — overrides GEN"]
        PG2["Pre-generation suppression"]
        SEC2["Scientific execution audit\nphases · methodology · clusters"]
        BF["Benchmark firewall\ncross-metric contamination"]
        ZC2["Zero-contamination core\nhard_fail_non_bypassable"]
        RQ["Research document quality\n+ reviewer authenticity"]
        TG2["Trust / execution gate\nchecklist"]
    end

    GEN --> PG2
    PG2 -->|pass| GEN
    PG2 -->|fail| HALT["HALT\nno report emitted"]
    GEN --> SEC2 --> BF --> ZC2 --> RQ --> TG2
    TG2 -->|pass| OUT2["Published output"]
    TG2 -->|fail| HALT

    HALT -.-> MEM["Failure memory\nfeeds phase 0 next run"]
```

**Flags:** `ORION_HALT_ON_TRUST_GATE_FAILURE`, `ORION_HALT_ON_ONTOLOGY_FAILURE`, `ORION_X_ZERO_CONTAMINATION`

---

## 8. Optional Scale-Out Components

These extend throughput and coordination; they **do not** relax contamination rules.

```mermaid
flowchart LR
    VNEXT["orion_vnext_system\n(core pipeline)"]

    VNEXT --> DC["orion_distributed_core\nMCP · Kafka · semantic voting swarm"]
    VNEXT --> EXP["orion_expansion\nmultimodal · GraphRAG · adaptive orchestration"]
    VNEXT --> MEM["orion_memory\nvector store · semantic memory"]

    DC --> HGFC2["HGFC L5 swarm"]
    EXP --> HGFC2
    EXP --> Q2["QIPSR / analytics"]
```

**Flags:** `ORION_SWARM_AUTO_ON_VNEXT`, `ORION_EXPANSION_AUTO_ON_VNEXT`

---

## 9. Literature vs. Synthesis Priority (Lexicographic)

Formal policy: **mission integrity overrides embedding convenience.** Semantic similarity is always ranked last.

```mermaid
flowchart LR
    subgraph LITP["Literature retrieval priority (top → bottom)"]
        direction TB
        L1a["1 Operational ecosystem"]
        L2a["2 Deployment ecosystem"]
        L3a["3 Benchmark ecosystem"]
        L4a["… physical · workflow · failure modes"]
        L5a["13 Semantic similarity LAST"]
        L1a --> L2a --> L3a --> L4a --> L5a
    end

    subgraph SYNP["Final synthesis priority (top → bottom)"]
        direction TB
        S1a["1 Operational ecosystem"]
        S2a["2 Physical process"]
        S3a["3 Deployment environment"]
        S4a["… lineage · credibility · reproducibility"]
        S5a["16 Semantic similarity LAST"]
        S1a --> S2a --> S3a --> S4a --> S5a
    end
```

---

## 10. Component Map (Implementation)

```mermaid
flowchart TB
    API["API / CLI entry"]

    API --> VN["orion_vnext_system.py"]
    VN --> STG["orion_stage_logging.py"]
    VN --> LIN["orion_execution_lineage.py"]

    VN --> SEC_CORE["config/orion_x_scientific_execution_core.py"]
    VN --> MASTER["config/orion_x_master_orchestration.py"]
    VN --> REG2["config/orion_x_domain_registry.py"]
    VN --> IMM["orion_domain_immutability_core.py"]

    VN --> LORCH["integrations/literature/orchestrator.py"]
    VN --> LED["orion_evidence_ledger.py"]
    VN --> GAP2["scientific_gap_intelligence.py"]

    VN --> QENG["semantic_engine/\nliterature_methodology_qipsr.py"]
    VN --> HGFC3["orion_semantic_cognition/"]

    VN --> AGT["agents/\ncoordinator · planner · gap · literature …"]
    VN --> BF2["config/orion_x_benchmark_firewall.py"]
    VN --> ZC3["config/orion_x_zero_contamination.py"]
    VN --> TG3["trust_execution_gate.py"]

    VN -.-> DC2["orion_distributed_core/"]
    VN -.-> EXP2["orion_expansion/"]
    VN -.-> MEM2["orion_memory/ memmory/"]
```

---

## How to Use These Diagrams

| Audience | Recommended views |
|----------|-------------------|
| Paper / grant | §1 Overview, §2 Layers, §5 Evidence flow |
| Engineering onboarding | §3 Twelve stages, §10 Component map |
| Reproducibility audit | §4 Eighteen phases, §7 Validator stack |
| Architecture review | §2 Layers, §6 Cognition, §8 Scale-out |

For narrative detail on each box, see [METHODOLOGY.md](./METHODOLOGY.md).

---

*Diagrams reflect ORION X / vNext as implemented in this repository.*
