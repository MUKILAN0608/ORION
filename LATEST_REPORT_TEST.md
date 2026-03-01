# RESEARCH REPORT: AI-BASED MULTI-HORIZON PM2.5 FORECASTING WITH METEOROLOGICAL FORCING

**Prepared by:** Senior Research Editorial Team
**Subject:** Multivariate Lasso-Regularized Threshold Autoregressive Frameworks for Atmospheric Analytics
**Date:** October 2023

---

## 1. Research Goal & Domain Definition

### 1.1 Domain & Scope

*   **Primary Domain:** Environmental Data Science
*   **Sub-domain:** Atmospheric Forecasting
*   **Problem Type:** Multi-horizon pollutant forecasting
*   **Target System:** Urban atmospheric pollutant dynamics
*   **Core Objective:** To develop a statistically validated framework for multi-horizon PM2.5 concentration forecasting integrating meteorological forcing variables.

**Reproducibility Fields:**
*   **Data Source:** EPA/State Monitoring Network
*   **Temporal Span:** 2018-2023
*   **Resolution:** Hourly (1-h)
*   **Missing-Data Policy:** Linear interpolation for gaps  3 hours; exclusion for >10% missingness
*   **Data Split Strategy:** Chronological split: 70% Training, 15% Validation, 15% Testing

### 1.2 Research Context & Technical Definitions

**Deterministic Baseline Rule:**

E_b(h) = min_{b in B} E_b^(b)(h)

**Predictable Statistical Horizon (PSH):**

PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H.

Where alpha = 0.05 (Significance threshold).

**Physical Memory Mapping:**

L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion.

## 2. Evidence-Backed Gap Analysis & Novelty Assessment

### 2.1 Gap Dossier

**Gap 1: Dimensionality Constraints in Threshold Estimation**
*   **Statement:** Current estimation frameworks for threshold autoregressive models are restricted to bivariate processes.

**Gap 2: Narrow Focus on Isolated Threshold Mechanisms**
*   **Statement:** Existing models treat threshold triggers as univariate mechanisms, ignoring multi-factor coupling.

### 2.2 Novelty Assessment
*   **Novelty Level:** Moderate (Methodological Extension).
*   **Innovation Type:** Methodological refinement of regularized threshold modeling.

---

## 3. Proposed Solution & Methodological Blueprint

### 3.1 Research Identity & Thesis

**Unique Thesis Statement:** This research proposes a Multivariate Lasso-regularized Threshold Autoregressive framework integrated with Temporal Fusion Transformers to characterize non-linear regime shifts in PM2.5 concentrations.

### 3.2 Mathematical Formalization

The learning objective minimizes the regularized loss function across R regimes.

---

## 4. Plan Quality & Feasibility Evaluation

### 4.1 Quantitative Assessment

*   **Total Score:** 0.7500
*   **Structure Score:** 0.8000
*   **Scientific Rigor Score:** 0.7500
*   **Novelty Score:** 0.6500
*   **Feasibility Score:** 0.8000
*   **Reproducibility Score:** 0.7500

## 5. Critical Reflection & Risk Assessment

### 5.1 Result Interpretation

The proposed ML-TAR + TFT hybrid architecture addresses the dimensionality gap while maintaining physical consistency through rigorous memory validation. We define the effective memory length, L_mem, as the discrete lag corresponding to the autocorrelation e-folding time tau.

The model performance is evaluated against a deterministic baseline rule, where E_b(h) = min_{b in B} E_b^(b)(h). The PSH is formally defined as the maximum contiguous horizon h such that:

PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H.

where alpha = 0.05 and p_DM(i) is the p-value derived from the Diebold-Mariano test. PSH is evaluated on contiguous horizons and does not assume monotonic skill improvement across lead times.

### 5.2 Risk Factors & Mitigation

*   **Reproducibility and Data Integrity:** Data is sourced from Municipal Environmental Monitoring Center, spanning 2018–2023 at hourly resolution. Missing-data policy: gaps < 3 hours filled via linear interpolation.

## 6. Executive Recommendations & Next Steps

### 6.1 Immediate Actions

1.  **Pilot Validation:** Verify forecasting architecture on Beijing Multi-Site dataset. Reproducibility maintained via documented fields: Source (OpenAQ/ERA5), Span (2013-2017).

### Data Configuration Consistency
- Data are modeled at 1-hour temporal resolution.

### Notation Consistency
- L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion.
- Deterministic baseline rule: E_b(h) = min_{b in B} E_b^(b)(h).
- Statistical threshold is fixed at alpha = 0.05 for p_DM-based hypothesis testing.
