# ORION Methodology Diagram

## PNG (for Word / LaTeX / slides)

**Primary file:** [`orion-methodology-diagram.png`](./orion-methodology-diagram.png)

Open in your file browser: `orion/docs/methodology/orion-methodology-diagram.png`

## Mermaid (editable / export to SVG)

Paste into [mermaid.live](https://mermaid.live) to export SVG or PDF.

```mermaid
flowchart TB
    subgraph S1["1. Input & memory validation"]
        P0["Phase 0: Prior-failure memory check"]
        IN["Topic + constraints"]
    end

    subgraph S2["2. Ontology & domain governance"]
        P1["Phases 1–2: Mission + domain lock"]
        P58["Phases 5–8: Methodology, benchmark, deployment, ops locks"]
    end

    subgraph S3["3. Problem formalization"]
        P34["Phases 3–4: Problem statement + scientific gap"]
        P911["Phases 9–11: Purge, decontamination, retrieval whitelist"]
    end

    subgraph S4["4. Evidence acquisition"]
        P12["Phase 12: Multi-source literature retrieval"]
        P13["Phase 13: Literature intelligence extraction"]
    end

    subgraph S5["5. Methodology & benchmark design"]
        P14["Phase 14: Problem-native methodology"]
        P15["Phase 15: Benchmark generation"]
    end

    subgraph S6["6. Synthesis & validation"]
        P16["Phase 16: Scientific writing"]
        P17["Phase 17: Ontology-native clusters"]
        P18["Phase 18: Validator audit"]
    end

    subgraph MOD["Supporting modules"]
        QIPSR["QIPSR"]
        HGFC["HGFC"]
        MEM["Memory L0–L4"]
        AGT["Domain agents"]
    end

    IN --> P0 --> P1 --> P58 --> P34 --> P911 --> P12 --> P13 --> P14 --> P15 --> P16 --> P17 --> P18
    MOD -.-> S4
    MOD -.-> S5
    MOD -.-> S6
```

## Figure caption (paper)

**Figure X.** ORION methodology workflow. Six macro stages implement an 18-phase validator-first contract: governance and problem locks (Phases 0–11) precede literature retrieval; problem-native methodology and benchmarks follow evidence extraction; synthesis ends with a fail-closed validator audit.
