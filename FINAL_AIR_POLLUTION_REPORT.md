# ORION Research Report
## Topic: AI-Based Air Pollution Prediction and Atmospheric Modeling

## 1) Goal Dossier

### Domain and Scope
- **Domain:** Environmental AI
- **Sub-domain:** Air pollution prediction and atmospheric modeling
- **In scope:** Forecasting PM2.5, PM10, NO2, O3; weather-driven pollution patterns; city-level and station-level forecasting
- **Out of scope:** Graph anomaly detection, fraud detection, and unrelated AI tasks

### Core Research Problem
Many current air quality models give weak forecasts during sudden weather changes and pollution spikes. This limits early warning quality and policy use.

### Research Objectives
- Build a reliable short-term and next-day air pollution prediction system.
- Improve model behavior during extreme pollution events.
- Keep the method clear, reproducible, and practical for public agencies.

### Research Questions
- Which AI model gives the most stable forecasts for PM2.5 and NO2 across seasons?
- How much do weather and atmospheric variables improve forecast quality?
- Which data preparation steps reduce error during pollution peaks?

### Constraints and Assumptions
- Use only publicly available datasets.
- Keep methods understandable and reproducible.
- Assume station data and weather data can be aligned by time and location.

### Success Criteria
- Lower forecast error than standard baselines.
- Strong performance during high-pollution episodes.
- Consistent results across at least two cities or regions.

---

## 2) Evidence-Backed Gap and Novelty Analysis

### Gap 1: Weak peak-event prediction
- **Statement:** Many models perform well on average days but underperform during extreme pollution days.
- **Why unresolved:** Training data is imbalanced; peak events are fewer than normal days.
- **Solution direction:** Use event-aware training and targeted validation for high-pollution periods.

### Gap 2: Limited integration of atmospheric drivers
- **Statement:** Some models use pollutant history only and underuse key atmospheric variables.
- **Why unresolved:** Multi-source data integration can be noisy and harder to maintain.
- **Solution direction:** Build a clean feature pipeline combining pollution, weather, and boundary-layer indicators.

### Gap 3: Low transferability across regions
- **Statement:** Models trained in one city often degrade in another city.
- **Why unresolved:** Emission patterns, local weather, and station density vary by region.
- **Solution direction:** Evaluate cross-city generalization and include region-aware calibration.

### Novelty Position
This work is novel because it combines:
- event-focused learning for pollution spikes,
- atmospheric variable integration in a clean pipeline,
- and cross-region robustness testing in one unified forecasting framework.

---

## 3) Solution Blueprint (Traceable Plan)

### Research Identity
- **Unique thesis:** A practical AI forecasting framework that is accurate on normal days and reliable during pollution peaks by combining pollutant history with atmospheric context.
- **Why this is not generic:** It explicitly targets peak-event reliability and cross-region transfer, not just average error.

### Hypotheses
- **H1:** Adding atmospheric variables improves PM2.5 and NO2 forecast accuracy.
- **H2:** Event-aware training improves high-pollution-day performance.
- **H3:** Region-aware calibration improves transfer to new cities.

### Gap-to-Solution Traceability
- **Gap 1 (peak-event weakness) →** event-aware loss + peak-focused validation.
- **Gap 2 (atmospheric underuse) →** structured feature set with weather and atmospheric indicators.
- **Gap 3 (poor transferability) →** cross-city testing and calibration strategy.

### Dataset Strategy (Public Only)
- **Beijing Multi-Site Air Quality Dataset (UCI):** station-level pollutants + weather.
- **US EPA AQS:** broad US station coverage for PM2.5/NO2/O3.
- **OpenAQ (optional extension):** global station data for transfer tests.

### Model Strategy
- **Baseline 1:** XGBoost regression (tabular baseline).
- **Baseline 2:** LSTM time-series model.
- **Proposed model:** Temporal Fusion Transformer (or equivalent sequence model) with engineered atmospheric features.

### Evaluation Protocol
- **Primary metrics:** MAE, RMSE.
- **Peak-event metric:** MAE on top pollution percentile days.
- **Generalization test:** train on City A, test on City B.
- **Validation setup:** rolling time-window validation to prevent time leakage.

### Ablation and Stress Tests
- Remove atmospheric features and measure performance drop.
- Remove event-aware training and compare peak-day errors.
- Test robustness under missing data scenarios.

### Execution Roadmap
1. Collect and align station + weather datasets.
2. Clean data and handle missing values.
3. Build baseline models (XGBoost, LSTM).
4. Train proposed model with atmospheric features.
5. Run peak-event evaluations.
6. Run cross-city transfer evaluations.
7. Package reproducible pipeline and final report.

### Risk and Mitigation
- **Data quality risk:** missing and noisy station records → robust imputation + quality flags.
- **Model drift risk:** seasonal changes → periodic retraining and seasonal validation.
- **Deployment risk:** city transfer failure → region-aware calibration layer.

### Reproducibility Plan
- Fixed random seeds.
- Versioned dataset snapshots.
- Saved preprocessing scripts and model configs.
- Full experiment logs and metric tables.

---

## 4) Plan Quality Score

- **Overall quality:** Strong
- **Structure:** High
- **Scientific rigor:** High
- **Novelty:** Medium-High
- **Feasibility:** High
- **Reproducibility:** High

---

## 5) Critical Reflection

### What is supported
The proposed plan is well aligned with air pollution prediction and atmospheric modeling. It uses suitable public datasets, clear baselines, and practical validation.

### What is not yet proven
Real-world deployment impact still depends on local data quality, sensor reliability, and continuous retraining in production.

### Key limitations
- Extreme events remain hard to predict when training examples are rare.
- Cross-city transfer may still drop in regions with very different emission patterns.
- Meteorological data quality can vary by source and time.

### Next steps
- Add uncertainty estimates to forecast outputs.
- Expand to more cities with different climates.
- Build an operational test with daily update cycles.

---

## 6) Executive Recommendation

Proceed with this research plan. It is domain-correct, methodologically sound, and practical for environmental forecasting use cases. Keep focus on peak-event reliability and cross-region stability to maximize scientific and policy value.
