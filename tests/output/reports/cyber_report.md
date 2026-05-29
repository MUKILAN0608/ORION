# Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion


## 1. Research Identity

**Title:** Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion

**Primary domain:** Cybersecurity Operations Intelligence

**Secondary domain:** SOC Threat Detection and Response

**Subdomain:** EDR and Network Telemetry Correlation

**Application domain:** Enterprise-Scale Analyst Triage and Containment


## 2. Problem Definition

The operational problem is to preserve analyst-trustworthy threat correlation when EDR, network-flow, and identity telemetry are evaluated under sub-minute correlation latency, analyst triage budgets, schema-robust parsers. The deployment challenge is containing attack-chain progression before triage queues saturate and containment decisions lag behind lateral movement.


## 3. Research Gap

SOC analytics for Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion now ingest EDR, flow, and identity telemetry at scale, yet the operational question is whether correlation remains decision grade when dwell time stretches and MITRE ATT&CK progression spans multiple control planes. In practice, early signals that appear low risk in isolation can compound into campaign level exposure; triage queues saturate, lateral movement windows widen, and containment actions arrive after coordination quality has already degraded.
The failure mechanism is systems level. Graph based telemetry fusion is often too shallow to preserve attack path continuity, calibration drifts under adversarial change, and detection to investigation latency budgets are misaligned with how analysts actually clear queues under sustained load. Sub minute alert requirements, cross site residency, stream throughput limits, and 24/7 reliability further tighten the design space, forcing trade offs between freshness, fidelity, and auditability that many pipelines only partially satisfy.
Graph based Threat Propagation for Enterprise SOCs illustrates how modern platforms can raise detection sensitivity on enterprise telemetry, though end to end attack chain behavior and analyst queue stability are still evaluated too narrowly. What the evidence collectively suggests is stronger channel level performance than unified, deployment stable reasoning across EDR, network telemetry, and analyst workflow under realistic enterprise conditions.
Closing the gap likely requires a SOC intelligence stack that unifies EDR behavior, network flow dependencies, MITRE aligned progression modeling, and triage state into one uncertainty aware prioritization loop. The emphasis should be on scalable, auditable stability as telemetry schemas and attack campaigns evolve—not on incremental alert volume.


## 4. Scientific Contribution

The contribution unifies EDR, network-flow, and analyst-triage reasoning into one attack-progression model with uncertainty-aware alert prioritization. Deployment novelty is enterprise-scale correlation within sub-minute latency budgets. Robustness contribution targets novel TTP generalization, schema drift, and analyst-queue stability under sustained campaigns.


## 5. Technical Architecture

Operational workflow for Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion:
1. Normalize EDR, identity, and network-flow telemetry into a unified attack-progression schema.
2. Correlate events into MITRE-aligned chains with uncertainty-aware alert prioritization.
3. Route high-confidence chains to analyst triage queues within sub-minute latency budgets.
4. Validate containment recommendations against schema drift and sustained campaign load.
5. Deploy with SIEM/XDR playbooks, analyst feedback loops, and containment audit trails.
Runtime constraints: sub-minute correlation latency; analyst triage budgets; schema-robust parsers.


## 6. Benchmark Governance

Evaluation should use MITRE ATT&CK-aligned campaign replay, EDR-labeled intrusion sets, and analyst-centric metrics (time-to-triage, containment delay, alert precision under volume stress) instead of generic throughput baselines. Dataset anchors: CIC-IDS2017, LANL unified host/network. Operational metrics: time-to-triage, containment delay. Required baselines: graph threat baseline, Transformer IDS.


## 7. Stress Testing

For Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion, stress tests should include lateral-movement campaigns, schema drift, alert-volume spikes, analyst-queue saturation, and adversarial telemetry perturbations. Stress evaluation should include distribution shift, rare-event regimes, infrastructure overload, synchronization failure, and runtime instability under sustained operational load.


## 8. Deployment Realism

Deployment for Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion integrates with enterprise SIEM/XDR pipelines, Kafka-style telemetry buses, and analyst workbenches. Sub-minute correlation latency is mandatory; overload appears when alert volume exceeds triage capacity. Hybrid cloud analytics must respect tenant isolation while schema drift requires hot-swappable parsers and containment playbooks validated under campaign-scale load. Infrastructure assumptions include Kafka telemetry bus, SIEM integration, tenant isolation.


## 10. Reproducibility

Reproducibility package: document dataset sources and preprocessing configuration; record model architecture, hyperparameters, random seeds, and training schedule; capture hardware specifications (CPU/GPU, memory), measured inference latency, and deployment assumptions including sub-minute correlation latency; analyst triage budgets; schema-robust parsers. Publish experiment protocols for train/validation splits, OOD stress suites, and ablation settings. Anchor literature datasets include Graph-based Threat Propagation for Enterprise SOCs.


## 11. Scientific Verdict

SOC analytics for Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion now ingest EDR, flow, and identity telemetry at scale, yet the operational question is whether correlation remains decision grade when dwell time stretches and MITRE ATT&CK progression spans multiple control planes. In practice, early signals that appear low risk in isolation can compound into campaign level exposure; triage queues saturate, lateral movement windows widen, and containment actions arrive after coordination quality has already degraded. The failure mechanism is systems level. Graph based telemetry fusion is often too shallow to preserve attack path continuity, calibration drifts under adversarial change, and detection to investigation latency budgets are misaligned with how analysts actually clear queues under sustained load. Sub minute alert requirements, cross site residency, str...

Scientifically, the direction is strong when attack-chain reasoning is validated end-to-end rather than per telemetry channel. Deployment feasibility requires stable analyst workflows under alert-volume pressure. Scalability potential depends on schema-robust correlation across heterogeneous enterprise environments.
