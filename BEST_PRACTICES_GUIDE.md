# ORION AI: BEST PRACTICES FOR RESEARCH IDEATION

## How to Use ORION Effectively

ORION is a research-grade automated ideation assistant. Unlike generic chatbots, it expects clear research intent and reward deeper, more specific topic formulations with richer outputs.

---

## 1. Crafting Your Research Topic

### ✅ GOOD: Specific Research Questions in Topic

**Example:**
```
How can we improve robustness of neural networks against adversarial attacks 
while maintaining computational efficiency in mobile deployment scenarios?
```

**Why it works:**
- Clear scope boundary (mobile, not datacenter)
- Identifies trade-off explicitly (robustness ↔ efficiency)
- Implies evaluation criteria naturally
- ORION will extract sharp research questions and constraints

### ❌ WEAK: Generic, Unfocused Topics

**Example:**
```
machine learning
```

**Why it fails:**
- ORION will treat this as AI4Science broadly
- Output goals will lack scope constraint
- Plans will be generic baselines, not novel research

### 📌 BEST PRACTICE: Topic Template

Structure your topic using this template for optimal ORION output:

```
[Research Area] focused on [specific problem] to achieve [goal/capability] 
in [domain/application], addressing [key trade-off or bottleneck].
```

**Example:**
```
Reinforcement learning focused on safe exploration in continuous control to achieve 
sample-efficient training in robotics, addressing the exploration-exploitation trade-off 
with constraint satisfaction.
```

---

## 2. Interpreting the Goal Dossier

ORION's Goal Dossier output is *not* a summary—it's a **research constraint specification** that downstream agents (gap, planner) will enforce.

### What to Look For

#### A. Domain & Scope
- **Check:** Are your actual scope boundaries reflected?
- **If wrong:** Topic may have been interpreted too broadly. You may need to clarify scope in the topic itself.

**Example:**
```
Input: "Robust multimodal assistants"
Bad output domain: "General AI" (too broad)
Good output domain: "AI for Science (AI4Science) — Multimodal LLMs" (scoped)
```

#### B. Research Questions
- **Check:** Do RQ1, RQ2, RQ3 match your intent?
- **If good:** Downstream gaps will be extracted directly from these RQs.

**Example:**
```
RQ1: How can we decompose ambiguous multi-view architectures into testable components?
RQ2: What is the specific (isolation) contribution of attention vs. weighting in fusion?
RQ3: Can differentiable solvers improve gradient stability in heterogeneous views?
```

#### C. Success Criteria
- **Check:** Are the 3 evidence signals measurable and publication-relevant?
- **If weak:** Your topic may need stronger claim specificity.

---

## 3. Evaluating the Gap Analysis

ORION's Gap Dossier is the **core innovation signal**. High-quality gaps = publishable research.

### Gap Quality Checklist

Each of your 3 gaps should have:

- [ ] **Evidence-backed**: Gap statement directly supported by a quote or finding from literature
- [ ] **Unresolved**: Explicitly explains why existing literature hasn't closed this gap
- [ ] **Actionable**: Candidate solution direction is concrete and testable
- [ ] **Novel**: Publishability assessment confirms it's not an incremental extension

### Gap Novelty Levels (Interpret Correctly)

| Level | What It Means | Publishability |
|-------|--------------|-----------------|
| **Low** | Incremental improvement to existing methods | Workshop/minor venue |
| **Moderate** | Methodological contribution or new perspective | Good conference + specialized journal |
| **High** | Addresses known limitation with novel approach | Top-tier venue |
| **Very High** | Paradigm-shifting or multi-disciplinary | Nature / Science / Top-tier venues |

### Red Flags 🚨

If your gaps show these, the topic may need refinement:

```
❌ Gap Statement: "Most papers don't use technique X"
   → This is not a gap, it's a method choice. Ask: Why won't X work? What blocker exists?

❌ Evidence from summary: "Not specified" or "Not mentioned"
   → Gap is not grounded in literature. Reconsider whether you have enough evidence.

❌ Why unresolved: "No one has tried it"
   → This suggests research opportunity, but not necessarily a *gap*. 
      Danger: Your solution may not solve any real problem.

❌ Uniqueness Opportunities: Generic (e.g., "Apply approach to new domain")
   → Topic is too exploratory. Add more specificity to guide ORION toward deeper innovation.
```

---

## 4. Understanding the Research Plan

ORION's Solution Blueprint is **immediately executable**. It's designed to be handed to a grad student or research team as a project specification.

### Plan Quality Checklist

- [ ] **Unique Thesis**: Is the "Why not generic baseline?" statement convincing?
- [ ] **Gap Traceability**: Can you trace from each gap to the proposed mechanism?
- [ ] **Hypothesis Rigor**: Main hypothesis is testable; supporting hypotheses are specific?
- [ ] **Datasets Feasible**: All datasets are publicly available (no synthetic data required)?
- [ ] **Ablation Plan**: Are the ablation studies specific enough to isolate novelty?
- [ ] **Evaluation Metrics**: Primary metrics are standard (AUC, F1, etc.) or novel but justified?
- [ ] **7-Step Roadmap**: Can you execute this in sequence without external guidance?
- [ ] **Risk Mitigation**: Does every identified risk have a concrete mitigation strategy?
- [ ] **Reproducibility**: Can someone reproduce this exactly (seeds, versions, artifacts)?

### Common Plan Issues & Fixes

| Issue | How ORION Manifests | Your Fix |
|-------|------------------|----------|
| **Weak novelty** | Unique thesis is vague; looks like standard baseline | Sharpen your topic to emphasize the novel angle |
| **Missing datasets** | All datasets marked "Not confirmed publicly available" | Add data availability specificity to topic |
| **Vague ablations** | Ablation plan lists high-level components, not specific variants | Gap dossier may be too broad; narrow the focus |
| **Impossible timeline** | 7-step roadmap looks 6–12 month effort for a semester project | Scope is too large; split topic into subproblems |

---

## 5. Interpreting Plan Quality Scores

ORION uses a 5-dimensional rubric. Understanding the breakdown helps you identify what to strengthen.

### Rubric Dimensions

```
Total Score = 0.20×Structure + 0.25×Scientific Rigor + 0.20×Novelty 
            + 0.20×Feasibility + 0.15×Reproducibility
```

### Score Interpretation

| Score | Interpretation | Action |
|-------|----------------|--------|
| **0.7–1.0** | Exceptional research proposal ready for funding submission | Go ahead; this is publishable |
| **0.5–0.7** | Strong research plan with minor gaps | Execute with periodic self-review against rubric |
| **0.3–0.5** | Moderate plan; good learning opportunity but novelty/rigor concerns | Refine gap specificity; sharpen unique thesis |
| **< 0.3** | Weak plan; generic or infeasible | Restart with more focused topic |

### Debugging Low Scores

```
Low Novelty Score?
  → Your plan reads too much like existing work
  → Action: Topic may be asking for incremental variation. 
             Add more ambition or specificity to gap definition.

Low Reproducibility Score?
  → Plan lacks seeds, versioning, artifact details
  → Action: This is often a planner prompt limitation. 
            Manually add these details before execution.

Low Feasibility Score?
  → Risk mitigation feels generic; roadmap is vague
  → Action: Topic may be too exploratory. Add concrete milestones to topic.

Low Scientific Rigor Score?
  → Evaluation protocol is weak; hypotheses are vague
  → Action: Strengthen your research questions in the topic itself.
```

---

## 6. Using ORION Iteratively

ORION is best used **iteratively**, not as a one-shot system.

### Iteration Loop (Recommended)

**Round 1: Broad Topic Exploration**
```bash
python main.py --topic "Your rough area of interest"
```
- Review Goal Dossier: Are RQs sharp?
- Review Gap Analysis: Are gaps compelling?
- Action: Refine topic based on insights

**Round 2: Focused Topic**
```bash
python main.py --topic "Your refined topic with clearer scope & goals"
```
- Review Plans: Do all 4 strategies feel distinct?
- Check Evaluation Scores: Which dimension is weakest?
- Action: Identify bottleneck (novelty? rigor? feasibility?)

**Round 3: Sharp Topic**
```bash
python main.py --topic "Your final, scoped topic addressing identified bottlenecks"
```
- Review Top-Scoring Plan: Is this publishable?
- Review Reflection: Are limitations correctly identified?
- Action: Proceed to research execution OR circle back if still weak

### Example Iteration

**Round 1:**
```
Topic: "Machine learning for anomaly detection"

Gap 1: "Most papers use simple baselines"
→ Problem: Not evidence-backed, too generic
```

**Round 2:**
```
Topic: "Graph neural networks for multimodal anomaly detection in cloud infrastructure, 
         addressing the challenge of false positives in heterogeneous sensor fusion"

Gap 1: "Existing ensemble fusion methods treat multi-view signals independently, 
        missing cross-view dependencies"
Gap 2: "Current methods lack component-level isolation (which view/component contributes most?)"
→ Better: Grounded in real problem, addresses specific blindness
```

**Round 3:**
```
Topic: "Robust multi-view graph anomaly detection via differentiable linear solvers, 
         focusing on gradient stability in heterogeneous sensor fusion to enable 
         real-time anomaly attribution without manual calibration"

Plan Score: 0.72 (strong) with high novelty, feasibility, and reproducibility
→ Ready to execute
```

---

## 7. Best Practices Checklist

Before running ORION:

- [ ] **Topic Specificity**: Does your topic contain 2+ constraints (scope, goal, domain)?
- [ ] **Clear Intent**: Can you explain in 1 sentence why this is a research gap?
- [ ] **Feasible Timeline**: Is this doable in your available time/resources?
- [ ] **Literature Exists**: Are there 3+ related papers on arXiv?

When reviewing ORION output:

- [ ] **Goals**: RQs match your intent; scope boundaries are explicit
- [ ] **Gaps**: All 3 gaps are evidence-backed, unresolved, and actionable
- [ ] **Plan**: Unique thesis is non-obvious; ablation study isolates novelty
- [ ] **Scores**: Rubric breakdown reveals strengths/weaknesses; you understand why
- [ ] **Reflection**: Limitations are real constraints you've considered

Before execution:

- [ ] **Reproducibility**: You have all seeds, versions, artifact plans from the plan
- [ ] **Risk Mitigation**: You understand and accept/mitigate all identified risks
- [ ] **Timeline**: The 7-step roadmap fits your schedule with buffer for unknowns
- [ ] **Baseline**: You know what you're improving over (from "Why not generic baseline?")

---

## 8. Common Misuses & How to Avoid Them

### ❌ Misuse 1: Expecting ORION to Read Your Mind

```
You: "Give me a research idea"
ORION: [Returns overly generic output]

Why: ORION has no context. It's responding to an empty prompt.

Fix: "I'm interested in efficient large language model inference. 
      Can you generate research ideas around speculative decoding in resource-constrained environments?"
```

### ❌ Misuse 2: Ignoring Plan Quality Scores

```
You: [Gets a 0.4 plan quality score]
You: "Looks good, let's proceed"

Reality: 0.4 is weak. Plan likely has major novelty or feasibility issues.

Fix: Review the rubric breakdown. Which dimension is low?
     • Low novelty? Sharpen your unique contribution.
     • Low feasibility? Refine timeline or risk mitigation.
```

### ❌ Misuse 3: Treating Output as Dogma

```
ORION: "Here's your 7-step roadmap"
You: [Execute exactly as written without thinking]

Reality: ORION is a tool, not a research supervisor. Plans need human judgment.

Fix: Use ORION's plan as a starting point. Your domain expertise should guide refinements.
     If ORION's risk mitigation seems weak, strengthen it yourself.
```

### ❌ Misuse 4: Single-Shot Usage

```
You: [Run once, get output, submit to conference]

Reality: First-round output is often not polished. Iteration improves dramatically.

Fix: Use the 3-round iteration loop above. Each round refines your topic + ORION's output.
```

---

## 9. Integrating ORION into Your Research Workflow

### Phase 1: Ideation (Weeks 1–2)
- Run ORION with 3–5 rough topics
- Evaluate Gap Analysis for each
- Select the most compelling research direction

### Phase 2: Design (Weeks 3–4)
- Run ORION iteratively on refined topic
- Align with your advisor on gaps and plan
- Finalize experimentspecification from ORION plan

### Phase 3: Execution (Weeks 5+)
- Use ORION plan as specification
- Conduct literature review to validate gaps
- Execute 7-step roadmap
- Track deviations and adapt as needed

### Phase 4: Publication (During + After)
- Use Goal Dossier + Gap Analysis in paper introduction
- Use Gap-to-Solution Traceability in method section
- Use Evaluation Rubric feedback to strengthen results section
- Reference ORION's risk analysis in limitations

---

## 10. Prompt Engineering Tips for Advanced Users

### Tighten Novelty via Topic Specificity

**Weak:**
```
Deep learning for time series forecasting
```

**Strong:**
```
Uncertainty-aware temporal graph networks for multivariate time series forecasting, 
addressing the challenge of distribution shift in out-of-distribution scenarios 
while maintaining computational efficiency for real-time inference.
```

→ The strong version cues ORION to look for novelty in uncertainty quantification + OOD robustness + efficiency trade-offs.

### Steer Gap Analysis via Problem Framing

**Default:**
```
Topic: Anomaly detection in graphs
```

**Steered (toward methodological gap):**
```
Systematic disentanglement of architectural components in multi-view graph anomaly detection, 
resolving ambiguity about whether improvements come from fusion topology vs. attention mechanisms.
```

→ ORION now looks for gaps in isolation and attribution, not just performance.

### Influence Strategy Frames via Topic

**To favor efficiency-focused plans:**
```
Lightweight yet effective methods for anomaly detection in mobile-deployed edge scenarios...
```

**To favor robustness-focused plans:**
```
Adversarially robust and distribution-shift resilient anomaly detection...
```

---

## Summary

ORION is a **professional research ideation tool**, not a decision maker. Use it to:

1. **Clarify** your research intent (Goal Dossier)
2. **Ground** your novelty in literature (Gap Analysis)
3. **Specify** your execution plan (Solution Blueprint)
4. **Evaluate** your plan's rigor (Rubric Scoring)
5. **Refine** iteratively (3-round loop)

Success comes from **clear topic formulation + iterative refinement**, not single-shot usage.

---

**Last Updated:** February 27, 2026
**ORION Version:** Production-Grade Research Assistant v2.0
**Status:** Ready for deployment in research labs
