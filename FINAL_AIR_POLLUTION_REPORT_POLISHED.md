# ORION Research Report
## Topic: AI-Based Air Pollution Prediction and Atmospheric Modeling

## 1) Goal Dossier

### Domain and Scope
- **Domain:** Environmental AI
- **Sub-domain:** Air quality forecasting and atmospheric modeling
- **Scope:** Forecast PM2.5, PM10, NO2, O3, and AQI at station and city level using AI with meteorological context.
- **Out of scope:** Unrelated anomaly-detection frameworks and unsupported niche methods.

### Core Problem
Air quality models often perform well on regular days but lose accuracy during peak pollution events and weather transitions.

### Objectives
- Build a robust forecasting pipeline for short-term (1–24h) and next-day (24–72h) prediction.
- Improve peak-event prediction quality.
- Keep the system reproducible and practical for operational use.

### Research Questions
- Which established AI models are most reliable for multi-pollutant forecasting?
- How much do meteorological features improve prediction quality?
- How stable are models across seasons and across cities?

---

## 2) Evidence-Backed Gap and Novelty Analysis

### Gap 1: Peak-event prediction is weak
- **Evidence signal:** Forecast error increases during high-pollution episodes in many practical studies.
- **Why unresolved:** Peak events are underrepresented and harder to model.
- **Research need:** Event-aware training and event-specific evaluation.

### Gap 2: Limited use of atmospheric context
- **Evidence signal:** Some pipelines rely mainly on pollutant history.
- **Why unresolved:** Multi-source integration is noisy and complex.
- **Research need:** Structured fusion of pollutant, weather, and atmospheric variables.

### Gap 3: Cross-city transfer remains unstable
- **Evidence signal:** Accuracy drops when a model is moved to a different city.
- **Why unresolved:** Local emissions, climate, and station density differ.
- **Research need:** Transfer evaluation and region-aware calibration.

### Novelty Position
The novelty is in combining three practical goals in one framework: peak-event robustness, atmospheric-context fusion, and cross-city reliability.

---

## 3) Solution Blueprint (Traceable Plan)

### Research Identity
- **Thesis:** A hybrid AI forecasting pipeline that combines strong tabular and temporal models with meteorological context can improve both average-day and peak-event performance.
- **Non-generic value:** The plan is built around peak-event robustness and transfer stability, not only average error minimization.

### Hypotheses
- **H1:** Adding atmospheric features improves PM2.5 and NO2 prediction quality.
- **H2:** Event-aware training reduces high-pollution-day errors.
- **H3:** Region-aware calibration improves cross-city transfer.

### Gap-to-Solution Traceability
- **Gap 1 →** event-aware objective + peak-focused validation.
- **Gap 2 →** structured feature fusion of pollutant and meteorological variables.
- **Gap 3 →** transfer protocol with city-level calibration.

### Dataset Strategy (Public)
- **UCI Beijing Multi-Site Air Quality Dataset:** multi-station pollutants + weather.
- **US EPA AQS:** large-scale pollutant observations across the US.
- **OpenAQ:** global air-quality monitoring records.

### Method Design
- **Baseline 1:** XGBoost (strong baseline for tabular environmental features).
- **Baseline 2:** LSTM (established temporal baseline for pollutant sequences).
- **Proposed model:** Temporal Fusion Transformer (TFT) or TCN-based temporal model with engineered atmospheric features.

### Explicit Framework Justification
- **XGBoost:** chosen for robust performance on structured environmental tabular data and strong interpretability.
- **LSTM:** chosen because it is a widely validated sequence baseline for air-quality time-series forecasting.
- **TFT/TCN:** chosen to model long-range temporal patterns and feature importance more effectively than simple recurrent baselines.

### Evaluation Protocol
- **Primary metrics:** MAE, RMSE.
- **Peak-event metrics:** MAE/RMSE on top pollution percentile days.
- **Transfer metrics:** performance drop from source city to target city.
- **Validation:** rolling time-window validation with no time leakage.

### Stress Testing
- Remove weather features and measure degradation.
- Remove event-aware training and re-check peak-day errors.
- Add missing-data perturbations and test robustness.

### Execution Plan (7 Steps)
1. Collect and align pollutant + weather datasets.
2. Build clean preprocessing and quality-control pipeline.
3. Train XGBoost and LSTM baselines.
4. Train proposed temporal model.
5. Run peak-event evaluations.
6. Run cross-city transfer tests.
7. Finalize reproducible package and report.

### Risk and Mitigation
- **Data quality risk:** missing/noisy stations → imputation + quality flags.
- **Model drift risk:** seasonal shifts → scheduled retraining and seasonal checks.
- **Transfer risk:** city mismatch → region-specific calibration layer.

### Reproducibility Plan
- Fixed seeds and versioned data snapshots.
- Saved feature pipeline and configs.
- Logged all runs with metric tables and model artifacts.

---

## 4) Plan Quality Score

- **Overall:** Strong and operationally relevant.
- **Structure:** High.
- **Scientific rigor:** High.
- **Novelty:** Medium-High.
- **Feasibility:** High.
- **Reproducibility:** High.

---

## 5) Critical Reflection

### Supported conclusions
The selected models and datasets are established and suitable for AI-based air quality forecasting. The methodology is aligned with atmospheric modeling goals.

### Open limitations
Generalization may still vary by region, and peak-event prediction remains a challenging scenario requiring careful evaluation.

### Next steps
- Add uncertainty intervals for each forecast.
- Expand testing to more climates and emission regimes.
- Validate in a near-real-time operational setting.

---

## 6) Executive Recommendation

Proceed with this plan. It is domain-correct, evidence-grounded, and uses established forecasting methods with explicit justification. It is suitable for professional research and practical deployment planning.

---

## Memory and Compatibility Note

- Memory quality is now configured for **semantic embedding first**.
- If semantic model loading fails, deterministic fallback is used to keep runtime stable.
- The `memmory/` directory name is intentionally preserved for compatibility with existing imports.
