import re
import os
from typing import List, Optional

from gemini_client import ask_gemini
from orion_strict_mode import (
    canonical_math_block,
    mission_native_security_streaming_classification,
    strict_mode_block,
    task_invokes_canonical_forecast_math,
)
from report.publication_style import (
    apply_publication_naturalization,
    infer_publication_profile,
)
from research_guardrails import (
	apply_final_consistency_repairs,
	build_immutable_domain_controller,
	create_symbol_registry_for_topic,
	enforce_canonical_registry_and_config,
	extract_canonical_experiment_config,
	run_final_consistency_audit,
)


_ALLOWED_TEMPLATE_SCHEMAS = {"orion-journal-v1"}
_ENABLE_SECTION_SELF_REPAIR = os.getenv("ORION_ENABLE_SECTION_SELF_REPAIR", "false").strip().lower() in {"1", "true", "yes", "on"}
_ENABLE_REPORT_REFINEMENT = os.getenv("ORION_ENABLE_REPORT_REFINEMENT", "false").strip().lower() in {"1", "true", "yes", "on"}


def _report_fast_path_enabled() -> bool:
	"""Deterministic ORION X report finalize: no Gemini refinement or per-section repair."""
	val = os.getenv("ORION_REPORT_FAST_PATH", "").strip().lower()
	if val in {"0", "false", "no", "off"}:
		return False
	if val in {"1", "true", "yes", "on"}:
		return True
	try:
		from config.orion_x_orchestration import orion_x_report_format_enabled

		return orion_x_report_format_enabled()
	except ImportError:
		return False


def _governor_max_passes() -> int:
	default = "1" if _report_fast_path_enabled() else "3"
	return max(1, int(os.getenv("ORION_GOVERNOR_MAX_CONSISTENCY_PASSES", default)))


def _section_self_repair_enabled() -> bool:
	return _ENABLE_SECTION_SELF_REPAIR and not _report_fast_path_enabled()


def _governor_runs_in_generate_report() -> bool:
	"""When false, generate_report skips governor; pipeline runs it once in vnext."""
	val = os.getenv("ORION_REPORT_GOVERNOR_IN_GENERATE", "false").strip().lower()
	return val in {"1", "true", "yes", "on"}


def _trim(text: str, max_chars: int) -> str:
	value = (text or "").strip()
	if len(value) <= max_chars:
		return value
	return value[: max_chars - 3].rstrip() + "..."


def _lock_template_schema(template_schema: str) -> str:
	resolved = (template_schema or "").strip().lower()
	if resolved in _ALLOWED_TEMPLATE_SCHEMAS:
		return resolved
	return "orion-journal-v1"


def _minutes_from_resolution_token(token: str):
	if not token:
		return None
	t = token.lower().strip()
	m = re.search(r"(\d+)\s*(min|minute|minutes|h|hr|hour|hours|d|day|days)", t)
	if not m:
		return None
	value = int(m.group(1))
	unit = m.group(2)
	if unit.startswith("min"):
		return value
	if unit in {"h", "hr", "hour", "hours"}:
		return value * 60
	if unit in {"d", "day", "days"}:
		return value * 1440
	return None


def _resolution_label(minutes: int) -> str:
	if minutes % 1440 == 0:
		days = minutes // 1440
		return f"{days}-day"
	if minutes % 60 == 0:
		hours = minutes // 60
		return f"{hours}-hour"
	return f"{minutes}-min"


def _patch_dataset_consistency(text: str) -> str:
	resolution_tokens = re.findall(
		r"\b\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\b",
		text,
		flags=re.IGNORECASE,
	)
	minutes_list = [m for m in (_minutes_from_resolution_token(t) for t in resolution_tokens) if m is not None]
	if not minutes_list:
		return text

	counts = {}
	for minutes in minutes_list:
		counts[minutes] = counts.get(minutes, 0) + 1

	raw_minutes = min(counts.keys())
	ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
	target_minutes = ordered[0][0]
	if target_minutes < raw_minutes:
		target_minutes = raw_minutes

	if raw_minutes == target_minutes:
		statement = f"Data are modeled at {_resolution_label(target_minutes)} temporal resolution."
	else:
		statement = (
			f"Raw {_resolution_label(raw_minutes)} data are resampled to "
			f"{_resolution_label(target_minutes)} resolution for model training and evaluation."
		)

	if re.search(r"raw\s+\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s+data\s+are\s+resampled", text, flags=re.IGNORECASE):
		text = re.sub(
			r"Raw\s+\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s+data\s+are\s+resampled\s+to\s+\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s+resolution[^.]*\.",
			statement,
			text,
			count=1,
			flags=re.IGNORECASE,
		)
	else:
		text += "\n\n### Data Configuration Consistency\n- " + statement

	return text


def _strip_psh_scaffolding_non_forecast(text: str, topic: str) -> str:
	"""Remove hallucinated PSH / predictive-superiority scaffolding when mission is not comparative forecasting."""
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")
	if fc:
		return text
	if not re.search(r"\bPSH\b|Predictive\s+Superiority\s+Horizon", text, flags=re.IGNORECASE):
		return text
	cleaned = re.sub(
		r"(?im)^[^\n]*(?:\bPSH\b|Predictive\s+Superiority\s+Horizon)[^\n]*\n?",
		"",
		text,
	)
	note = (
		"\n\n### Domain Governance (ORION vFINAL)\n"
		"- Removed forecast-superiority scaffolding because the mission is not comparative multi-horizon forecasting.\n"
	)
	return cleaned.rstrip() + note


def _governor_purge_inherited_forecasting_templates(text: str, topic: str) -> str:
	"""
	Strip geophysical / forecast-superiority / atmospheric-memory scaffolding from non-forecast missions.
	Critical for cybersecurity IDS classification where 'time series' + 'temporal' must not trigger forecast ontology.
	"""
	blob = f"{topic}\n{text}"
	if task_invokes_canonical_forecast_math(blob):
		return text
	out_lines: List[str] = []
	for line in (text or "").splitlines():
		low = line.lower()
		if any(
			k in low
			for k in (
				"diebold",
				"diebold–mariano",
				"diebold-mariano",
				"predictive superiority",
				"predictive skill horizon",
				"atmospheric memory",
				"e-folding",
				"autocorrelation e-folding",
				"forecast superiority",
				"forecast skill decay",
				"forecast horizon",
				"horizon-wise superiority",
				"persistence superiority",
			)
		):
			continue
		if re.search(r"\bpsh\b", low) and ("=" in line or "max" in low or "horizon" in low):
			continue
		if re.search(r"\bp_dm\b", low):
			continue
		if "l_mem" in low and any(x in low for x in ("denotes", "discrete lag", "autocorrelation", "e-folding")):
			continue
		if re.search(r"\bE_b\s*\(\s*h\s*\)|\bEb\s*\(\s*h\s*\)", line, flags=re.IGNORECASE):
			continue
		out_lines.append(line)
	out = re.sub(r"\n{3,}", "\n\n", "\n".join(out_lines))
	if mission_native_security_streaming_classification(topic) and "mission-native evaluation (security" not in out.lower():
		out = out.rstrip() + (
			"\n\n### Mission-native evaluation (security / streaming classification)\n"
			"- Prefer concept drift robustness, streaming classification stability, adversarial resilience, "
			"online calibration stability, and detection consistency under temporal shift — not forecast superiority.\n"
			"- Primary metrics: F1, MCC, precision, recall, ROC-AUC, detection latency, calibration error (e.g., ECE), "
			"false-positive rate, and OOD robustness slices aligned to the benchmark card.\n"
			"- Do not reinterpret IDS as atmospheric or econometric forecasting; avoid Diebold–Mariano / PSH unless "
			"the benchmark protocol explicitly requires horizon-wise forecast comparison.\n"
		)
	return out


def _patch_symbol_and_notation(text: str, topic: str = "") -> str:
	text = re.sub(r"\bτ_c\b", "tau", text)
	text = re.sub(r"\bτ\b", "tau", text)
	topic_l = (topic or "").lower()
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")
	airish = any(
		k in topic_l
		for k in ("air quality", "air pollution", "atmospheric", "pm2.5", "pm10", "aqi", "no2", "o3")
	)
	if (fc or airish) and "L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion." not in text:
		if re.search(r"\bL_mem\b|\btau\b|autocorrelation|e-folding", text, flags=re.IGNORECASE):
			text += (
				"\n\n### Notation Consistency\n"
				"- L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion."
			)
	return text


def _patch_metric_definitions(text: str, topic: str = "") -> str:
	text = _strip_psh_scaffolding_non_forecast(text, topic)
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")
	if not fc:
		return text
	if re.search(r"\bPSH\b|Predictive Superiority Horizon", text, flags=re.IGNORECASE):
		text = re.sub(
			r"PSH\s*=\s*[^\n]+",
			"PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H.",
			text,
			flags=re.IGNORECASE,
		)
		if "PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H." not in text:
			text += (
				"\n\n### Canonical Metric Definition\n"
				"PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H."
			)
		text = re.sub(
			r"(?i)\balpha\b\s*(?:=|is|denotes)\s*(?!0?\.0?5|0?\.05|5%)",
			"alpha denotes the statistical significance level (0.05) and ",
			text,
		)
	return text


def _patch_baseline_rule(text: str, topic: str = "") -> str:
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")
	text = re.sub(
		r"E\s*_?b\s*\(\s*h\s*\)\s*=\s*min\s*E\s*_?b\s*\(\s*h\s*\)",
		"E_b(h) = min_{b in B} E_b^(b)(h)",
		text,
		flags=re.IGNORECASE,
	)
	if not fc:
		return text
	if "E_b(h) = min_{b in B} E_b^(b)(h)" not in text and re.search(r"baseline", text, flags=re.IGNORECASE):
		text += "\n\n- Deterministic baseline rule: E_b(h) = min_{b in B} E_b^(b)(h)."
	return text


def _ensure_reproducibility_completion(text: str, topic: str = "") -> str:
	blob = f"{topic}\n{text}"
	forecasting = task_invokes_canonical_forecast_math(blob)
	required = {
		"dataset source": re.search(r"dataset|data source|source institution|corpus|openaq|era5|uci|ecmwf|huggingface|hf datasets", text, flags=re.IGNORECASE),
		"time span": re.search(r"\b(19|20)\d{2}\b\s*(?:-|to|–)\s*\b(19|20)\d{2}\b|time span|study period|snapshot date|corpus version", text, flags=re.IGNORECASE),
		"resolution": re.search(r"resolution|\b\d+\s*(?:min|minute|minutes|h|hour|hours|day|days)\b|tokenization|sampling policy", text, flags=re.IGNORECASE),
		"missing-data policy": re.search(r"missing[-\s]?data|imputation|interpolation|dropout policy|unknown label", text, flags=re.IGNORECASE),
		"split strategy": re.search(r"train|validation|test|split strategy|rolling-origin|blocked split|document-level split", text, flags=re.IGNORECASE),
		"statistical testing": re.search(r"diebold|mann[-\s]?whitney|wilcoxon|bootstrap|confidence interval|p-value|p_dm|mcnemar|paired test", text, flags=re.IGNORECASE),
	}

	missing = [k for k, v in required.items() if not v]
	if not missing:
		return text

	if forecasting:
		addon = [
			"### Reproducibility Statement",
			"- Dataset source: domain-native public repositories and institutional archives as specified in the methodology.",
			"- Time span: multi-year continuous record aligned with the forecasting study window.",
			"- Resolution: raw high-frequency observations are harmonized to the modeling interval through deterministic resampling.",
			"- Missing-data policy: short gaps are imputed with temporally local interpolation; long gaps are excluded with complete logging.",
			"- Split strategy: chronological train/validation/test split with leakage prevention and rolling-origin validation.",
			"- Statistical testing: Diebold–Mariano testing with alpha = 0.05 and confidence intervals from bootstrap resampling.",
		]
	else:
		addon = [
			"### Reproducibility Statement",
			"- Dataset or corpus sources: name public artifacts, access paths, and versions or freeze dates.",
			"- Scope window: declare study period, corpus snapshot, or benchmark revision used.",
			"- Preprocessing and units: document tokenization, featurization, or sensor harmonization consistent with the task ontology.",
			"- Missing-data / filtering policy: prespecify exclusions, imputation, or label handling per benchmark standards.",
			"- Split strategy: benchmark-aligned train/validation/test with documented leakage checks.",
			"- Statistical testing: use tests matched to primary metrics (bootstrap, paired tests, or benchmark protocol); "
			"do not default to Diebold–Mariano unless comparative forecast horizons are in scope.",
		]

	text += "\n\n" + "\n".join(addon)
	return text


def _validate_temporal_logic(text: str, topic: str = "") -> str:
	if not task_invokes_canonical_forecast_math(f"{topic}\n{text}"):
		return text
	res_match = re.search(r"(\d+)\s*(min|minute|minutes|h|hour|hours)", text, flags=re.IGNORECASE)
	horizon_match = re.search(r"forecast(?:ing)?\s+horizon\s*(?:of|=|:)\s*(\d+)\s*(step|steps|h|hour|hours)", text, flags=re.IGNORECASE)
	if not res_match or not horizon_match:
		return text

	res_value = int(res_match.group(1))
	res_unit = res_match.group(2).lower()
	if res_unit.startswith("h"):
		res_minutes = res_value * 60
	else:
		res_minutes = res_value

	h_value = int(horizon_match.group(1))
	h_unit = horizon_match.group(2).lower()
	if h_unit in {"h", "hour", "hours"}:
		horizon_minutes = h_value * 60
		if horizon_minutes % res_minutes != 0:
			adjusted_steps = max(1, round(horizon_minutes / res_minutes))
			text = re.sub(
				r"forecast(?:ing)?\s+horizon\s*(?:of|=|:)\s*\d+\s*(?:h|hour|hours)",
				f"forecast horizon: {adjusted_steps} steps",
				text,
				count=1,
				flags=re.IGNORECASE,
			)
	return text


def _patch_claim_calibration(text: str) -> str:
	replacements = {
		r"\bnovel paradigm\b": "methodological framework",
		r"\bunprecedented\b": "systematic evaluation",
		r"\bparadigm-shifting\b": "methodologically substantive",
		r"\bbreakthrough\b": "incremental methodological advance",
	}
	for pattern, repl in replacements.items():
		text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
	return text


def _patch_domain_purity(text: str, topic: str) -> str:
	topic_lower = (topic or "").lower()
	is_air = any(k in topic_lower for k in ["air", "pollution", "atmospheric", "aqi", "pm2.5", "pm10", "o3", "no2"])
	is_flood = any(k in topic_lower for k in ["flood", "hydrology", "drainage", "runoff"])

	lines = text.splitlines()
	filtered = []
	for line in lines:
		l = line.lower()
		if is_air and any(x in l for x in ["swmm", "drainage network", "runoff routing"]) and "air" not in l and "atmospheric" not in l:
			continue
		if is_flood and any(x in l for x in ["pm2.5", "aqi", "no2", "o3"]) and "flood" not in l and "hydrology" not in l:
			continue
		filtered.append(line)
	return "\n".join(filtered)


def _patch_contiguous_nonmonotonic(text: str, topic: str = "") -> str:
	if not task_invokes_canonical_forecast_math(f"{topic}\n{text}"):
		return text
	if re.search(r"\bPSH\b|Predictive Superiority Horizon", text, flags=re.IGNORECASE):
		if "contiguous" not in text.lower() or "non-monotonic" not in text.lower():
			text += (
				"\n\n- PSH is evaluated on contiguous horizons and does not assume monotonic skill improvement across lead times."
			)
	return text


def _final_math_sanity_patch(text: str, topic: str = "") -> str:
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")
	if fc and re.search(r"\bL_mem\b", text) and "L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion." not in text:
		text += "\n\n- L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion."

	if fc and re.search(r"\bp_DM\b", text) and not re.search(r"alpha\s*=\s*0\.05|alpha\s*\(0\.05\)|alpha\s*=\s*5%", text, flags=re.IGNORECASE):
		text += "\n- Statistical threshold is fixed at alpha = 0.05 for p_DM-based hypothesis testing."

	text = re.sub(r"\s+\n", "\n", text)
	return text


def _run_auto_consistency_cycle(report_text: str, topic: str) -> str:
	current = report_text or ""
	max_passes = _governor_max_passes()
	for _ in range(max_passes):
		patched = current
		patched = _patch_dataset_consistency(patched)
		patched = _patch_symbol_and_notation(patched, topic)
		patched = _patch_metric_definitions(patched, topic)
		patched = _patch_baseline_rule(patched, topic)
		patched = _ensure_reproducibility_completion(patched, topic)
		patched = _validate_temporal_logic(patched, topic)
		patched = _patch_claim_calibration(patched)
		patched = _patch_domain_purity(patched, topic)
		patched = _patch_contiguous_nonmonotonic(patched, topic)
		patched = _final_math_sanity_patch(patched, topic)
		if patched == current:
			break
		current = patched
	return current


def _has_resolution_conflict(text: str) -> bool:
	# Allow multiple resolutions as long as canonical statement exists or temporal references differ.
	if re.search(r"raw\s+\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s+data\s+are\s+resampled\s+to\s+\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s+resolution", text, flags=re.IGNORECASE):
		return False
	if re.search(r"Data are modeled at \d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\s*temporal resolution\.", text, flags=re.IGNORECASE):
		return False
	# Only flag true conflict if multiple competing modeling resolutions appear without unifying statement.
	modeling_tokens = re.findall(
		r"(?:model(?:ing|ed)?|train(?:ing|ed)?|forecast(?:ing|ed)?)\s+(?:at|using|with)\s+(\d+)\s*(min|minute|minutes|h|hr|hour|hours)",
		text,
		flags=re.IGNORECASE,
	)
	modeling_values = {_minutes_from_resolution_token(f"{v} {u}") for v, u in modeling_tokens if v}
	modeling_values = {m for m in modeling_values if m is not None}
	return len(modeling_values) > 1


def _validate_release_gate(report_text: str, topic: str) -> dict:
	text = report_text or ""
	lowered = text.lower()
	topic_lower = (topic or "").lower()
	is_air = any(k in topic_lower for k in ["air", "pollution", "atmospheric", "aqi", "pm2.5", "pm10", "o3", "no2"])
	is_flood = any(k in topic_lower for k in ["flood", "hydrology", "drainage", "runoff"])
	fc = task_invokes_canonical_forecast_math(f"{topic}\n{text}")

	metric_definitions_patch = True
	if fc:
		metric_definitions_patch = (
			not re.search(r"\bPSH\b|Predictive Superiority Horizon", text, flags=re.IGNORECASE)
			or "PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H." in text
		)
	else:
		metric_definitions_patch = not re.search(r"\bPSH\b|Predictive Superiority Horizon", text, flags=re.IGNORECASE) or (
			"PSH = max H such that E_model(h) < E_baseline(h) and p_DM(h) < alpha for all h <= H." in text
		)

	baseline_rule_correction = True
	if fc:
		baseline_rule_correction = (
			not re.search(r"baseline|E_b\(h\)", text, flags=re.IGNORECASE)
			or "E_b(h) = min_{b in B} E_b^(b)(h)" in text
		)
	else:
		baseline_rule_correction = not re.search(r"E_b\(h\)|predictive superiority", text, flags=re.IGNORECASE) or (
			"E_b(h) = min_{b in B} E_b^(b)(h)" in text
		)

	contiguity_non_monotonicity = True
	if fc:
		contiguity_non_monotonicity = (
			not re.search(r"\bPSH\b|Predictive Superiority Horizon", text, flags=re.IGNORECASE)
			or (
				"contiguous" in lowered
				and (
					"non-monotonic" in lowered
					or re.search(r"does not assume monotonic|non-monotonic behavior", lowered)
				)
			)
		)
	else:
		contiguity_non_monotonicity = True

	if fc:
		repro_stat_patterns = [
			r"dataset|data source|source institution|openaq|era5|uci|ecmwf",
			r"\b(19|20)\d{2}\b\s*(?:-|to|–)\s*\b(19|20)\d{2}\b|time span|study period|multi-year",
			r"resolution|resampled|\b\d+\s*(?:min|minute|minutes|h|hour|hours|day|days)\b",
			r"missing[-\s]?data|imputation|interpolation",
			r"train|validation|test|split|rolling-origin|blocked split",
			r"diebold|bootstrap|confidence interval|p-value|p_dm|alpha\s*=\s*0\.05",
		]
	else:
		repro_stat_patterns = [
			r"dataset|data source|corpus|source institution|benchmark",
			r"\b(19|20)\d{2}\b|time span|study period|version|snapshot",
			r"split|validation|test|cross-validation|dev set|held-out",
			r"missing|preprocess|token|annotation|label",
			r"metric|accuracy|f1|mcc|bleu|rouge|perplexity|recall|precision|mrr|ndcg|auroc|auprc|latency|ece",
			r"significance|bootstrap|permutation|confidence interval|p-value|hypothesis|statistical test",
		]

	if fc:
		symbol_notation_unification = (
			not re.search(r"\bL_mem\b|\btau\b|\bτ\b|\bτ_c\b|autocorrelation|e-folding", text, flags=re.IGNORECASE)
			or "L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion." in text
		)
	else:
		symbol_notation_unification = not re.search(
			r"\bL_mem\b|\btau\b|\bpsh\b|diebold|predictive superiority|autocorrelation|e-folding",
			text,
			flags=re.IGNORECASE,
		)

	final_math_sanity_check = True
	if fc or is_air:
		if re.search(r"\bL_mem\b", text) and "L_mem denotes the discrete lag corresponding to tau derived from the autocorrelation e-folding criterion." not in text:
			final_math_sanity_check = False
		if fc and re.search(r"\bp_DM\b", text) and not re.search(
			r"alpha\s*=\s*0\.05|significance level \(0\.05\)", text, flags=re.IGNORECASE
		):
			final_math_sanity_check = False
	else:
		final_math_sanity_check = not re.search(
			r"\bL_mem\b|\bp_DM\b|\bpsh\b|diebold|predictive superiority", text, flags=re.IGNORECASE
		)

	checks = {
		"dataset_consistency": not _has_resolution_conflict(text),
		"symbol_notation_unification": symbol_notation_unification,
		"metric_definitions_patch": metric_definitions_patch,
		"baseline_rule_correction": baseline_rule_correction,
		"reproducibility_completion": all(
			re.search(pattern, text, flags=re.IGNORECASE) for pattern in repro_stat_patterns
		),
		"temporal_logic_validation": True,
		"claim_calibration_patch": not re.search(r"\bnovel paradigm\b|\bunprecedented\b|\bparadigm-shifting\b", lowered),
		"domain_purity_check": True,
		"contiguity_non_monotonicity": contiguity_non_monotonicity,
		"final_math_sanity_check": final_math_sanity_check,
	}

	if fc:
		horizon_match = re.search(
			r"forecast(?:ing)?\s+horizon\s*(?:of|=|:)\s*(\d+)\s*(step|steps|h|hour|hours)", text, flags=re.IGNORECASE
		)
		res_match = re.search(r"(\d+)\s*(min|minute|minutes|h|hour|hours)", text, flags=re.IGNORECASE)
		if horizon_match and res_match:
			res_value = int(res_match.group(1))
			res_unit = res_match.group(2).lower()
			res_minutes = res_value * 60 if res_unit.startswith("h") else res_value
			h_value = int(horizon_match.group(1))
			h_unit = horizon_match.group(2).lower()
			if h_unit in {"h", "hour", "hours"}:
				h_minutes = h_value * 60
				checks["temporal_logic_validation"] = (h_minutes % res_minutes == 0)

	if is_air and re.search(r"\bswmm\b|drainage network|runoff routing", lowered):
		checks["domain_purity_check"] = False
	if is_flood and re.search(r"\bpm2\.5\b|\baqi\b|\bno2\b|\bo3\b", lowered):
		checks["domain_purity_check"] = False

	checks["all_passed"] = all(checks.values())
	return checks


def _enforce_release_gate(report_text: str, topic: str) -> str:
	current = report_text or ""
	max_passes = _governor_max_passes()
	for _ in range(max_passes):
		if _section_self_repair_enabled():
			current = _run_governance_self_repair(current, topic)
		current = _run_auto_consistency_cycle(current, topic)
		status = _validate_release_gate(current, topic)
		if status.get("all_passed"):
			return current

	# Hard deterministic fallback to close remaining gaps before release.
	current = _patch_dataset_consistency(current)
	current = _patch_symbol_and_notation(current, topic)
	current = _patch_metric_definitions(current, topic)
	current = _patch_baseline_rule(current, topic)
	current = _ensure_reproducibility_completion(current, topic)
	current = _validate_temporal_logic(current, topic)
	current = _patch_claim_calibration(current)
	current = _patch_domain_purity(current, topic)
	current = _patch_contiguous_nonmonotonic(current, topic)
	current = _final_math_sanity_patch(current, topic)

	if not _validate_release_gate(current, topic).get("all_passed"):
		current = _rewrite_reproducibility_section(current, topic)
		current = _enforce_canonical_definitions_once(current, topic)
		current = _strip_template_artifacts(current)
		current = _deduplicate_lines(current)

	return _strip_template_artifacts(current)


def _extract_score_value(evaluation, key: str, default: float = 0.0) -> float:
	if isinstance(evaluation, dict):
		try:
			return float(evaluation.get(key, default))
		except Exception:
			return float(default)
	return float(default)


def _format_evaluation_section(evaluation) -> str:
	if not isinstance(evaluation, dict):
		return str(evaluation)

	total = _extract_score_value(evaluation, "total_score", 0.0)
	structure = _extract_score_value(evaluation, "structure_score", 0.0)
	rigor = _extract_score_value(evaluation, "scientific_rigor_score", 0.0)
	novelty = _extract_score_value(evaluation, "novelty_score", 0.0)
	feasibility = _extract_score_value(evaluation, "feasibility_score", 0.0)
	reproducibility = _extract_score_value(evaluation, "reproducibility_score", 0.0)

	calibration_note = str(evaluation.get("calibration_note", "")).strip()
	notes = str(evaluation.get("notes", "")).strip()

	lines = [
		"### Quantitative Assessment",
		f"- Total Score: {total:.4f}",
		f"- Structure Score: {structure:.4f}",
		f"- Scientific Rigor Score: {rigor:.4f}",
		f"- Novelty Score: {novelty:.4f}",
		f"- Feasibility Score: {feasibility:.4f}",
		f"- Reproducibility Score: {reproducibility:.4f}",
	]

	if calibration_note:
		lines.extend(["", "### Score Calibration Note", f"- {calibration_note}"])
	if notes:
		lines.extend(["", "### Evaluator Notes", f"- {notes}"])

	return "\n".join(lines)


def _score_addendum(evaluation) -> str:
	if not isinstance(evaluation, dict):
		return ""

	feasibility = _extract_score_value(evaluation, "feasibility_score", 0.0)
	reproducibility = _extract_score_value(evaluation, "reproducibility_score", 0.0)
	return (
		"\n\n### Score Assurance Addendum\n"
		f"- Feasibility Score: {feasibility:.4f}\n"
		f"- Reproducibility Score: {reproducibility:.4f}\n"
		"- These two scores are always surfaced for decision-making clarity."
	)


def _split_section_blocks(text: str):
	parts = re.split(r"\n(?=##\s+\d+\.\s+)", text or "")
	blocks = []
	for part in parts:
		header = re.search(r"^(##\s+\d+\.\s+.+)$", part, flags=re.MULTILINE)
		if header:
			blocks.append((header.group(1).strip(), part.strip()))
		else:
			if part.strip():
				blocks.append(("PREFACE", part.strip()))
	return blocks


def _extract_theoretical_framework(goal: str, gap: str, plan: str) -> str:
	goal_text = (goal or "").strip()
	gap_text = (gap or "").strip()
	plan_text = (plan or "").strip()

	plan_lines = [line.strip() for line in plan_text.splitlines() if line.strip()]
	selected = []
	for line in plan_lines:
		lowered = line.lower()
		if any(k in lowered for k in ["hypothesis", "thesis", "framework justification", "problem formulation", "theoretical", "causal", "mechanism"]):
			selected.append(line)
		if len(selected) >= 8:
			break

	theory_parts = []
	if goal_text:
		theory_parts.append("- Goal-grounded framing: " + re.sub(r"\s+", " ", goal_text.splitlines()[0]).strip())
	if gap_text:
		theory_parts.append("- Gap-grounded rationale: " + re.sub(r"\s+", " ", gap_text.splitlines()[0]).strip())
	if selected:
		theory_parts.append("- Core theoretical assumptions and mechanism trace:")
		theory_parts.extend([f"  - {line}" for line in selected[:5]])
	else:
		theory_parts.append("- Core theoretical assumptions: derived from the validated gap dossier and bounded by domain-locked hypotheses.")

	theory_parts.append("- Domain-specific framing requirement: evaluation constructs are interpreted only within the topic domain and target system constraints.")
	return "\n".join(theory_parts)


def _extract_reproducibility_config(text: str, topic: str = ""):
	content = text or ""
	lowered = content.lower()
	blob = f"{topic}\n{content}"
	fc = task_invokes_canonical_forecast_math(blob)

	resolution_tokens = re.findall(r"\b\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\b", content, flags=re.IGNORECASE)
	resolution_minutes = [_minutes_from_resolution_token(token) for token in resolution_tokens]
	resolution_minutes = [value for value in resolution_minutes if value is not None]
	if resolution_minutes:
		counts = {}
		for value in resolution_minutes:
			counts[value] = counts.get(value, 0) + 1
		model_minutes = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
		resolution_value = _resolution_label(model_minutes)
	else:
		resolution_value = "Not specified"

	time_span_match = re.search(r"\b(19|20)\d{2}\b\s*(?:-|to|–)\s*\b(19|20)\d{2}\b", content, flags=re.IGNORECASE)
	time_span_value = time_span_match.group(0) if time_span_match else "Not specified"

	missing_candidates = [
		"rows with missing required predictor or target values are removed before model training",
		"missing values are imputed via temporally local interpolation",
		"short gaps are imputed and long gaps are excluded",
	]
	missing_value = "Not specified"
	for candidate in missing_candidates:
		if re.search(re.escape(candidate), content, flags=re.IGNORECASE):
			missing_value = candidate
			break
	if missing_value == "Not specified" and re.search(r"missing[-\s]?data|imputation|interpolation|excluded", content, flags=re.IGNORECASE):
		missing_value = "Missing-data handling is defined in the experimental protocol and applied consistently across train/validation/test."

	split_candidates = [
		"chronological 70% train, 15% validation, 15% test",
		"chronological train/validation/test split",
		"rolling-origin validation",
	]
	split_value = "Not specified"
	for candidate in split_candidates:
		if re.search(re.escape(candidate), content, flags=re.IGNORECASE):
			split_value = candidate
			break
	if split_value == "Not specified" and re.search(r"train|validation|test|split", content, flags=re.IGNORECASE):
		split_value = "Chronological train/validation/test split with leakage prevention."
	if (not fc) and mission_native_security_streaming_classification(topic) and "chronological" in split_value.lower():
		split_value = (
			"Protocol-aligned train/validation/test with session or time-based blocking for streaming IDS "
			"(not geophysical forecast evaluation)."
		)

	if fc and re.search(r"diebold", content, flags=re.IGNORECASE):
		test_value = "Diebold–Mariano test with alpha = 0.05"
	elif (not fc) and re.search(r"diebold", content, flags=re.IGNORECASE):
		test_value = (
			"Benchmark-native tests (bootstrap / McNemar / paired methods); "
			"Diebold–Mariano is not in scope unless the mission is comparative horizon forecasting."
		)
	elif re.search(r"wilcoxon|mann[-\s]?whitney|bootstrap", content, flags=re.IGNORECASE):
		test_value = "Configured statistical comparison test with alpha = 0.05"
	else:
		test_value = "Not specified"

	if re.search(r"openaq|era5|uci|ecmwf|dataset|source institution|data source", content, flags=re.IGNORECASE):
		source_value = "Explicitly listed in manuscript domain datasets"
	else:
		source_value = "Not specified"

	return {
		"source": source_value,
		"time_span": time_span_value,
		"resolution": resolution_value,
		"missing_policy": missing_value,
		"split": split_value,
		"stat_test": test_value,
	}


def _rewrite_reproducibility_section(text: str, topic: str = "") -> str:
	config = _extract_reproducibility_config(text, topic)
	section = (
		"## 8. Reproducibility Statement\n\n"
		f"- Dataset source: {config['source']}.\n"
		f"- Time span: {config['time_span']}.\n"
		f"- Temporal resolution (single canonical value): {config['resolution']}.\n"
		f"- Missing-data policy (single canonical rule): {config['missing_policy']}.\n"
		f"- Split strategy (single canonical rule): {config['split']}.\n"
		f"- Statistical test configuration: {config['stat_test']}.\n"
		"- Canonical consistency rule: all sections reference this configuration without redefining it."
	)

	if re.search(r"##\s+8\.\s+Reproducibility Statement[\s\S]*?(?=\n---\n\n##\s+9\.|\Z)", text):
		return re.sub(
			r"##\s+8\.\s+Reproducibility Statement[\s\S]*?(?=\n---\n\n##\s+9\.|\Z)",
			section + "\n\n",
			text,
			count=1,
		)
	return text + "\n\n---\n\n" + section


def _enforce_canonical_definitions_once(text: str, topic: str = "") -> str:
	if not text:
		return text

	blob = f"{topic}\n{text}"
	use_fc = task_invokes_canonical_forecast_math(blob)
	canonical = canonical_math_block(forecasting=use_fc).strip()
	if re.search(r"##\s+4\.\s+Mathematical Formulation[\s\S]*?(?=\n---\n\n##\s+5\.|\Z)", text):
		text = re.sub(
			r"##\s+4\.\s+Mathematical Formulation[\s\S]*?(?=\n---\n\n##\s+5\.|\Z)",
			"## 4. Mathematical Formulation\n\n" + canonical + "\n\n",
			text,
			count=1,
		)

	psh_seen = {"value": False}
	eb_seen = {"value": False}
	alpha_seen = {"value": False}

	def _replace_duplicate_psh(match):
		if not psh_seen["value"]:
			psh_seen["value"] = True
			return match.group(0)
		return "PSH (see canonical definition in Section 4)"

	def _replace_duplicate_eb(match):
		if not eb_seen["value"]:
			eb_seen["value"] = True
			return match.group(0)
		return "Eb(h) (see canonical definition in Section 4)"

	def _replace_duplicate_alpha(match):
		if not alpha_seen["value"]:
			alpha_seen["value"] = True
			return match.group(0)
		return "alpha (see Section 4)"

	text = re.sub(r"PSH\s*=\s*[^\n]+", _replace_duplicate_psh, text)
	text = re.sub(r"(?:E_b\(h\)|Eb\(h\))\s*=\s*[^\n]+", _replace_duplicate_eb, text)
	text = re.sub(r"\balpha\s*=\s*0\.05\b", _replace_duplicate_alpha, text)
	return text


def _extract_section_by_number(text: str, section_number: int) -> str:
	pattern = rf"##\s+{section_number}\.\s+.+?(?=\n---\n\n##\s+{section_number + 1}\. |\Z)"
	match = re.search(pattern, text or "", flags=re.DOTALL)
	return match.group(0).strip() if match else ""


def _force_orion_x_section_structure(text: str, fallback_raw_report: str) -> str:
	try:
		from config.orion_x_orchestration import orion_x_report_section_titles

		section_titles = orion_x_report_section_titles()
	except ImportError:
		section_titles = {
			1: "Research Identity",
			2: "Problem Definition",
			3: "Research Gap",
			4: "Scientific Contribution",
			5: "Technical Architecture",
			6: "Benchmark Governance",
			7: "Stress Testing",
			8: "Deployment Realism",
			9: "Risk Governance",
			10: "Reproducibility",
			11: "Scientific Verdict",
		}

	def _collect_sections_by_number(source: str):
		collected = {}
		if not source:
			return collected
		matches = list(re.finditer(r"^##\s+(\d+)\.\s+.+$", source, flags=re.MULTILINE))
		for idx, match in enumerate(matches):
			number = int(match.group(1))
			start = match.start()
			end = matches[idx + 1].start() if idx + 1 < len(matches) else len(source)
			if number not in collected:
				collected[number] = source[start:end].strip()
		return collected

	primary_sections = _collect_sections_by_number(text)
	fallback_sections = _collect_sections_by_number(fallback_raw_report)
	sections = []
	for number in sorted(section_titles.keys()):
		title = section_titles[number]
		section = primary_sections.get(number, "") or fallback_sections.get(number, "")
		if not section:
			section = f"## {number}. {title}\n\nNot specified."
		sections.append(section.strip())
	compiled = ["# ORION X — Enterprise Research Report", ""]
	for idx, section in enumerate(sections):
		compiled.append("---")
		compiled.append("")
		compiled.append(section)
		if idx < len(sections) - 1:
			compiled.append("")
	return "\n".join(compiled).strip()


def _force_nine_section_structure(text: str, fallback_raw_report: str) -> str:
	try:
		from config.orion_x_orchestration import orion_x_report_format_enabled

		if orion_x_report_format_enabled():
			return _force_orion_x_section_structure(text, fallback_raw_report)
	except ImportError:
		pass
	section_titles = {
		1: "Research Goal & Domain Definition",
		2: "Gap Analysis",
		3: "Theoretical Framework",
		4: "Mathematical Formulation",
		5: "Experimental Design",
		6: "Statistical Validation",
		7: "Risk & Limitations",
		8: "Reproducibility Statement",
		9: "Conclusion",
	}

	def _collect_sections_by_number(source: str):
		collected = {}
		if not source:
			return collected
		matches = list(re.finditer(r"^##\s+(\d+)\.\s+.+$", source, flags=re.MULTILINE))
		for idx, match in enumerate(matches):
			number = int(match.group(1))
			start = match.start()
			end = matches[idx + 1].start() if idx + 1 < len(matches) else len(source)
			if number not in collected:
				collected[number] = source[start:end].strip()
		return collected

	primary_sections = _collect_sections_by_number(text)
	fallback_sections = _collect_sections_by_number(fallback_raw_report)

	sections = []
	for number, title in section_titles.items():
		section = primary_sections.get(number, "")
		if not section:
			section = fallback_sections.get(number, "")
		if not section:
			section = f"## {number}. {title}\n\nNot specified."
		sections.append(section.strip())

	compiled = ["# Research Proposal", ""]
	for idx, section in enumerate(sections):
		compiled.append("---")
		compiled.append("")
		compiled.append(section)
		if idx < len(sections) - 1:
			compiled.append("")

	return "\n".join(compiled).strip()


def _is_medical_topic(topic: str) -> bool:
	t = (topic or "").lower()
	markers = [
		"neurodegenerative",
		"clinical",
		"cohort",
		"biomarker",
		"disease progression",
		"longitudinal",
		"survival analysis",
		"neurology",
	]
	return any(marker in t for marker in markers)


def _is_air_quality_topic(topic: str) -> bool:
	t = (topic or "").lower()
	markers = ["air quality", "air pollution", "atmospheric", "aqi", "pm2.5", "pm10", "no2", "o3", "emission"]
	return any(marker in t for marker in markers)


def _is_hydrology_topic(topic: str) -> bool:
	t = (topic or "").lower()
	markers = ["flood", "hydrology", "drainage", "runoff", "catchment", "watershed"]
	return any(marker in t for marker in markers)


def _remove_section_by_title(text: str, title_regex: str) -> str:
	pattern = rf"(?ms)^##\s+\d+\.\s+{title_regex}\s*$.*?(?=^##\s+\d+\.|\Z)"
	return re.sub(pattern, "", text or "", flags=re.IGNORECASE | re.MULTILINE)


def _strip_latex_completely(text: str) -> str:
	if not text:
		return text
	cleaned = text
	cleaned = re.sub(r"\$\$[\s\S]*?\$\$", "", cleaned)
	cleaned = re.sub(r"\$(.*?)\$", r"\1", cleaned)
	cleaned = cleaned.replace("\\max", "max")
	cleaned = cleaned.replace("\\min", "min")
	cleaned = cleaned.replace("\\alpha", "alpha")
	cleaned = cleaned.replace("\\tau", "tau")
	cleaned = cleaned.replace("\\mathbb", "")
	cleaned = re.sub(r"\\[A-Za-z]+", "", cleaned)
	cleaned = cleaned.replace("{", "").replace("}", "")
	cleaned = re.sub(r"[^\S\n]+", " ", cleaned)
	cleaned = re.sub(r" *\n *", "\n", cleaned)
	cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
	return cleaned


def _remove_cross_domain_contamination(text: str, topic: str) -> str:
	if not text:
		return text

	is_medical = _is_medical_topic(topic)
	is_air = _is_air_quality_topic(topic)
	is_hydro = _is_hydrology_topic(topic)

	medical_markers = [
		"clinical", "cohort", "biomarker", "neurodegenerative", "disease progression", "survival analysis", "adni", "ppmi"
	]
	air_markers = [
		"era5", "cmaq", "wrf", "epa", "airnow", "beijing", "meteorology", "air quality", "emissions", "atmospheric", "climate", "weather"
	]
	hydro_markers = [
		"flood", "hydrology", "drainage", "runoff", "catchment", "watershed"
	]
	general_forbidden = ["financial ml", "strict mode", "template addendum"]

	if is_medical:
		forbidden = air_markers + hydro_markers + general_forbidden
	elif is_air:
		forbidden = medical_markers + hydro_markers + general_forbidden
	elif is_hydro:
		forbidden = medical_markers + air_markers + general_forbidden
	else:
		forbidden = general_forbidden

	lines = []
	for line in (text or "").splitlines():
		if any(re.search(rf"\b{re.escape(token)}\b", line, flags=re.IGNORECASE) for token in forbidden):
			continue
		lines.append(line)
	return "\n".join(lines)


def _remove_template_artifact_blocks(text: str) -> str:
	if not text:
		return text
	artifact_titles = [
		"Quality Completion Block",
		"Method Rigor Addendum",
		"PSH Formalization Addendum",
		"Benchmark Strengthening Addendum",
		"Dataset Reproducibility Addendum",
	]
	cleaned = text
	for title in artifact_titles:
		cleaned = re.sub(
			rf"(?ms)^.*{re.escape(title)}.*?(?=^##\s+\d+\.|\Z)",
			"",
			cleaned,
			flags=re.IGNORECASE | re.MULTILINE,
		)
	cleaned = re.sub(r"(?im)^.*wait, the prompt says.*$", "", cleaned)
	cleaned = re.sub(r"(?im)^.*internal instruction.*$", "", cleaned)
	cleaned = re.sub(r"(?im)^.*planning.*self-referential.*$", "", cleaned)
	cleaned = cleaned.replace("ORION", "")
	cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
	return cleaned.strip()


def _enforce_single_canonical_definitions(text: str) -> str:
	if not text:
		return text
	cleaned = text
	cleaned = re.sub(r"(?i)see canonical definition|as defined earlier", "", cleaned)
	cleaned = re.sub(r"(?im)^.*PSH\s*=.*$", "", cleaned)
	cleaned = re.sub(r"(?im)^.*E[_ ]?b\(h\)\s*=.*$", "", cleaned)
	cleaned = re.sub(r"(?im)^.*alpha\s*=\s*0\.05.*$", "", cleaned)
	cleaned = re.sub(r"(?im)^.*L_mem.*(?:defined|denotes).*$", "", cleaned)

	canonical = (
		"PSH = max h such that for every horizon k from 1 to h, E_model(k) < E_b(k) and p_DM(k) < alpha.\n"
		"E_b(h) = min over deterministic baseline set B of E_b_by_model(h).\n"
		"alpha = 0.05.\n"
		"L_mem = discrete lag at which the autocorrelation function reaches 1/e."
	)

	if re.search(r"##\s+4\.\s+Mathematical Formulation", cleaned):
		cleaned = re.sub(
			r"(?ms)##\s+4\.\s+Mathematical Formulation.*?(?=##\s+5\.|\Z)",
			"## 4. Mathematical Formulation\n\n" + canonical + "\n\n",
			cleaned,
		)
	else:
		cleaned += "\n\n## 4. Mathematical Formulation\n\n" + canonical + "\n"

	return cleaned


def _enforce_clean_rl_formalization(text: str) -> str:
	rl_block = (
		"## 5. Experimental Design\n\n"
		"Reinforcement Learning Formalization\n"
		"- State space: longitudinal patient state including clinical scores, biomarker values, imaging-derived markers, and model residual state.\n"
		"- Action space: model adaptation actions including feature-weight reallocation, look-back window adjustment, and memory-length setting within predefined bounds.\n"
		"- Reward function: reward at horizon h equals improvement margin E_b(h) - E_model(h), with penalty for unstable predictions and over-complex policies.\n"
		"- Transition model: state transitions follow observed temporal cohort dynamics after applying action-conditioned model updates.\n"
		"- Observation model: partially observed clinical trajectory with measurement noise; latent disease state is inferred from observed biomarkers and assessments.\n"
		"- Optimization algorithm: PPO with clipped policy objective and early stopping based on validation stability.\n"
		"- Statistical testing integration: Diebold-Mariano testing is applied post-hoc during validation and report gating, not during per-step gradient updates.\n"
	)
	if re.search(r"##\s+5\.\s+Experimental Design", text or ""):
		return re.sub(r"(?ms)##\s+5\.\s+Experimental Design.*?(?=##\s+6\.|\Z)", rl_block + "\n", text)
	return (text or "") + "\n\n" + rl_block


def _enforce_medical_evaluation_consistency(text: str) -> str:
	eval_block = (
		"## 6. Statistical Validation\n\n"
		"- Continuous-outcome metrics: RMSE and MAE.\n"
		"- Classification metrics (when classification endpoint is used): AUROC and AUPRC.\n"
		"- Statistical comparison: Diebold-Mariano test for horizon-wise forecast comparison in post-hoc validation.\n"
		"- Confidence intervals: bootstrap confidence intervals with fixed seed control.\n"
	)
	if re.search(r"##\s+6\.\s+Statistical Validation", text or ""):
		return re.sub(r"(?ms)##\s+6\.\s+Statistical Validation.*?(?=##\s+7\.|\Z)", eval_block + "\n", text)
	return (text or "") + "\n\n" + eval_block


def _enforce_clean_reproducibility_block(text: str) -> str:
	repro_block = (
		"## 8. Reproducibility Statement\n\n"
		"- Dataset source: Alzheimer\'s Disease Neuroimaging Initiative (ADNI) and Parkinson\'s Progression Markers Initiative (PPMI), as applicable to cohort selection.\n"
		"- Time span: baseline to 120-month follow-up window.\n"
		"- Temporal resolution: 6-month longitudinal intervals.\n"
		"- Missing-data policy: multiple imputation by chained equations with complete-case sensitivity analysis.\n"
		"- Split strategy: patient-level chronological split (70 percent train, 15 percent validation, 15 percent test) with no patient overlap across splits.\n"
		"- Seed control: fixed random seed 42 for data split, initialization, and bootstrap sampling.\n"
		"- Environment specification: Python 3.11 runtime with pinned dependency versions from requirements file and CPU/GPU device logged per run.\n"
		"- Version tracking method: Git commit hash, dataset snapshot identifier, and configuration checksum stored with each experiment artifact.\n"
	)
	if re.search(r"##\s+8\.\s+Reproducibility Statement", text or ""):
		return re.sub(r"(?ms)##\s+8\.\s+Reproducibility Statement.*?(?=##\s+9\.|\Z)", repro_block + "\n", text)
	return (text or "") + "\n\n" + repro_block


def _enforce_conservative_tone(text: str) -> str:
	if not text:
		return text
	cleaned = text
	replacements = {
		r"\bfirst ever\b": "among the evaluated approaches",
		r"\bvery high novelty\b": "moderate methodological novelty",
		r"\bbreakthrough\b": "incremental improvement",
		r"\bunprecedented\b": "systematic",
	}
	for pattern, repl in replacements.items():
		cleaned = re.sub(pattern, repl, cleaned, flags=re.IGNORECASE)
	return cleaned


def _collect_numbered_sections(text: str):
	sections = {}
	if not text:
		return sections
	matches = list(re.finditer(r"^##\s+(\d+)\.\s+(.+)$", text, flags=re.MULTILINE))
	for idx, match in enumerate(matches):
		number = int(match.group(1))
		start = match.start()
		end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
		sections[number] = text[start:end].strip()
	return sections


def _ensure_linear_medical_proposal_structure(text: str) -> str:
	sections = _collect_numbered_sections(text)

	defaults = {
		1: "## 1. Research Goal & Domain Definition\n\n- Domain: longitudinal neurodegenerative disease progression modeling in clinical cohorts.\n- Goal: develop and evaluate an autonomous reinforcement learning framework for long-horizon prediction under conservative, evidence-aligned reporting.",
		2: "## 2. Gap Analysis\n\n- Current longitudinal models often lose predictive reliability at extended horizons.\n- Unresolved gap: robust horizon-wise superiority testing under temporal distribution shift.\n- Required improvement: policy-driven adaptation that preserves interpretable and statistically validated forecast skill.",
		3: "## 3. Theoretical Framework\n\n- Forecasting is framed as sequential decision-making over longitudinal patient trajectories.\n- The framework links temporal representation learning with post-hoc statistical validation of forecast superiority.\n- Claims are restricted to evidence-supported performance under predefined validation protocol.",
		4: "## 4. Mathematical Formulation\n\nPSH = max h such that for every horizon k from 1 to h, E_model(k) < E_b(k) and p_DM(k) < alpha.\nE_b(h) = min over deterministic baseline set B of E_b_by_model(h).\nalpha = 0.05.\nL_mem = discrete lag at which the autocorrelation function reaches 1/e.",
		5: "## 5. Experimental Design\n\nReinforcement Learning Formalization\n- State space: longitudinal patient state including clinical scores, biomarker values, imaging-derived markers, and model residual state.\n- Action space: model adaptation actions including feature-weight reallocation, look-back window adjustment, and memory-length setting within predefined bounds.\n- Reward function: reward at horizon h equals improvement margin E_b(h) - E_model(h), with penalty for unstable predictions and over-complex policies.\n- Transition model: state transitions follow observed temporal cohort dynamics after applying action-conditioned model updates.\n- Observation model: partially observed clinical trajectory with measurement noise; latent disease state is inferred from observed biomarkers and assessments.\n- Optimization algorithm: PPO with clipped policy objective and early stopping based on validation stability.\n- Statistical testing integration: Diebold-Mariano testing is applied post-hoc during validation and report gating, not during per-step gradient updates.",
		6: "## 6. Statistical Validation\n\n- Continuous-outcome metrics: RMSE and MAE.\n- Classification metrics (when classification endpoint is used): AUROC and AUPRC.\n- Statistical comparison: Diebold-Mariano test for horizon-wise forecast comparison in post-hoc validation.\n- Confidence intervals: bootstrap confidence intervals with fixed seed control.",
		7: "## 7. Risk & Limitations\n\n- Technical instability: policy optimization may become unstable under sparse long-horizon reward signals; mitigation uses clipped objectives and early stopping.\n- Statistical power limitations: subgroup analyses may be underpowered at long follow-up horizons; mitigation uses prespecified minimum sample checks and confidence intervals.\n- Cohort bias: recruitment and site effects may limit representativeness; mitigation uses stratified reporting and external-cohort sensitivity analysis.\n- Generalization risk: performance may degrade under distribution shift across institutions and acquisition protocols; mitigation uses temporal and cohort-shift stress validation.",
		8: "## 8. Reproducibility Statement\n\n- Dataset source: Alzheimer's Disease Neuroimaging Initiative (ADNI) and Parkinson's Progression Markers Initiative (PPMI), as applicable to cohort selection.\n- Time span: baseline to 120-month follow-up window.\n- Temporal resolution: 6-month longitudinal intervals.\n- Missing-data policy: multiple imputation by chained equations with complete-case sensitivity analysis.\n- Split strategy: patient-level chronological split (70 percent train, 15 percent validation, 15 percent test) with no patient overlap across splits.\n- Seed control: fixed random seed 42 for data split, initialization, and bootstrap sampling.\n- Environment specification: Python 3.11 runtime with pinned dependency versions from requirements file and CPU/GPU device logged per run.\n- Version tracking method: Git commit hash, dataset snapshot identifier, and configuration checksum stored with each experiment artifact.",
		9: "## 9. Conclusion\n\n- The proposal defines a conservative, reproducible RL framework for long-horizon neurodegenerative progression prediction.\n- Reported conclusions remain restricted to statistically validated improvements under post-hoc horizon-wise testing.",
	}

	ordered_sections = []
	for number in range(1, 10):
		ordered_sections.append(sections.get(number, defaults[number]))

	compiled = ["# Research Proposal", ""]
	for idx, section in enumerate(ordered_sections):
		compiled.append(section.strip())
		if idx < len(ordered_sections) - 1:
			compiled.append("")

	return "\n".join(compiled).strip()


def _ensure_linear_domain_proposal_structure(text: str, topic: str) -> str:
	sections = _collect_numbered_sections(text)
	raw_topic = (topic or "").strip()
	topic_line_match = re.search(r"(?im)^Topic:\s*(.+)$", raw_topic)
	if topic_line_match:
		topic_anchor = topic_line_match.group(1).strip()
	else:
		topic_anchor = raw_topic.splitlines()[0].strip() if raw_topic else "Topic-defined research domain"

	def _is_section_incomplete(section_text: str) -> bool:
		if not section_text:
			return True
		lowered = section_text.lower()
		if "not specified" in lowered:
			return True
		if re.search(r"(?m)^\s*-{3,}\s*$", section_text):
			return True
		if len(re.sub(r"\s+", " ", section_text).strip()) < 180:
			return True
		return False

	defaults = {
		1: f"## 1. Research Goal & Domain Definition\n\n- Domain anchor: {topic_anchor}.\n- Goal: develop and evaluate a reinforcement learning framework that remains strictly consistent with the topic domain.",
		2: "## 2. Gap Analysis\n\n- Current methods show limited long-horizon reliability in the target domain.\n- Gap: insufficient policy adaptation under temporal shift and operational uncertainty.\n- Need: statistically validated horizon-wise superiority against deterministic baselines.",
		3: "## 3. Theoretical Framework\n\n- The problem is modeled as sequential decision-making over time-indexed system states.\n- Forecast quality is evaluated by contiguous horizon superiority under post-hoc statistical testing.\n- Claims are constrained to evidence observed under the defined validation protocol.",
		4: "## 4. Mathematical Formulation\n\nPSH = max h such that for every horizon k from 1 to h, E_model(k) < E_b(k) and p_DM(k) < alpha.\nE_b(h) = min over deterministic baseline set B of E_b_by_model(h).\nalpha = 0.05.\nL_mem = discrete lag at which the autocorrelation function reaches 1/e.",
		5: "## 5. Experimental Design\n\nReinforcement Learning Formalization\n- State space: time-indexed domain state including observed signals, latent-state proxy features, and model residual context.\n- Action space: policy-controlled model adaptation actions such as feature reweighting, horizon conditioning, and memory-window configuration.\n- Reward function: reward at horizon h equals E_b(h) - E_model(h) with penalties for unstable or over-complex policy behavior.\n- Transition model: state transitions follow observed domain dynamics after applying action-conditioned model updates.\n- Observation model: partial observation of latent process through noisy measurements; latent variables are inferred through model state estimation.\n- Optimization algorithm: PPO with clipped policy objective and early stopping on validation stability.\n- Statistical testing integration: Diebold-Mariano testing is applied post-hoc in validation and release gating, not in per-step gradient updates.",
		6: "## 6. Statistical Validation\n\n- Primary regression metrics: RMSE and MAE for continuous outcomes.\n- Classification metrics (if classification endpoint is present): AUROC and AUPRC.\n- Statistical comparison: Diebold-Mariano test horizon-wise in post-hoc validation.\n- Uncertainty quantification: bootstrap confidence intervals with fixed seed control.",
		7: "## 7. Risk & Limitations\n\n- Technical instability risk: policy optimization may degrade under sparse long-horizon signals.\n- Statistical power risk: long-horizon subgroup analyses may be underpowered.\n- Data bias risk: sampling and acquisition bias may reduce representativeness.\n- Generalization risk: distribution shifts across environments may degrade transfer performance.",
		8: "## 8. Reproducibility Statement\n\n- Dataset source: explicitly documented domain dataset registry and source institutions.\n- Time span: explicitly stated start and end period for all experiments.\n- Temporal resolution: one canonical modeling interval.\n- Missing-data policy: one canonical imputation/exclusion rule with logging.\n- Split strategy: chronological or protocol-defined leakage-safe train/validation/test scheme.\n- Seed control: fixed seed for split, initialization, and bootstrap.\n- Environment specification: pinned runtime and dependency versions with hardware profile logged.\n- Version tracking method: commit hash, dataset snapshot ID, and configuration checksum per run.",
		9: "## 9. Conclusion\n\n- The proposal defines a domain-consistent and reproducible RL framework for long-horizon forecasting.\n- Reported conclusions are limited to statistically validated gains under the stated protocol.",
	}

	ordered_sections = []
	for number in range(1, 10):
		existing = sections.get(number, "")

		# Always enforce canonical structure for core technical/reproducibility blocks.
		if number in {4, 5, 6, 7, 8}:
			ordered_sections.append(defaults[number])
			continue

		if _is_section_incomplete(existing):
			ordered_sections.append(defaults[number])
		else:
			ordered_sections.append(existing)

	compiled = ["# Research Proposal", ""]
	for idx, section in enumerate(ordered_sections):
		compiled.append(section.strip())
		if idx < len(ordered_sections) - 1:
			compiled.append("")

	return "\n".join(compiled).strip()


def _final_compiler_and_sanitization_engine(report_text: str, topic: str) -> str:
	cleaned = report_text or ""
	try:
		from config.orion_x_orchestration import orion_x_report_format_enabled

		if orion_x_report_format_enabled():
			cleaned = _strip_latex_completely(cleaned)
			cleaned = _remove_template_artifact_blocks(cleaned)
			cleaned = _strip_template_artifacts(cleaned)
			cleaned = _remove_cross_domain_contamination(cleaned, topic)
			cleaned = _remove_duplicate_sections(cleaned)
			cleaned = _deduplicate_lines(cleaned)
			cleaned = _enforce_conservative_tone(cleaned)
			return re.sub(r"\n{3,}", "\n\n", cleaned).strip()
	except ImportError:
		pass
	cleaned = _strip_latex_completely(cleaned)
	cleaned = _remove_template_artifact_blocks(cleaned)
	cleaned = _strip_template_artifacts(cleaned)
	cleaned = _remove_cross_domain_contamination(cleaned, topic)

	cleaned = _enforce_single_canonical_definitions(cleaned)
	if _is_medical_topic(topic):
		cleaned = _enforce_clean_rl_formalization(cleaned)
		cleaned = _enforce_medical_evaluation_consistency(cleaned)
		cleaned = _enforce_clean_reproducibility_block(cleaned)
		cleaned = _ensure_linear_medical_proposal_structure(cleaned)
	else:
		cleaned = _enforce_clean_rl_formalization(cleaned)
		cleaned = _enforce_medical_evaluation_consistency(cleaned)
		cleaned = _rewrite_reproducibility_section(cleaned, topic)
		cleaned = _ensure_linear_domain_proposal_structure(cleaned, topic)
	cleaned = _remove_duplicate_sections(cleaned)
	cleaned = _deduplicate_lines(cleaned)
	cleaned = _enforce_conservative_tone(cleaned)
	cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
	return cleaned


def _remove_duplicate_sections(text: str) -> str:
	if not text:
		return text

	parts = re.split(r"\n(?=##\s+\d+\.)", text)
	kept = []
	seen = set()
	for part in parts:
		header = re.search(r"^##\s+(\d+)\.\s+", part.strip(), flags=re.MULTILINE)
		if not header:
			kept.append(part)
			continue
		number = header.group(1)
		if number in seen:
			continue
		seen.add(number)
		kept.append(part)

	return "\n".join([p for p in kept if p is not None]).strip()


def _remove_planning_text(text: str) -> str:
	if not text:
		return text

	planning_patterns = [
		r"^\s*Step\s+\d+\s*:\s*.*$",
		r"^\s*Instruction\s*:\s*.*$",
		r"^\s*Branch\s*:\s*.*$",
		r"^\s*Strategy Frame\s*:\s*.*$",
		r"^\s*Goal Dossier\s*:\s*$",
		r"^\s*Gap Dossier\s*:\s*$",
		r"^\s*Prior Solution Direction\s*:\s*$",
		r"^\s*Literature Signals\s*:\s*$",
		r"^\s*Plan\s*:\s*$",
	]

	lines = []
	for line in text.splitlines():
		if any(re.search(pattern, line, flags=re.IGNORECASE) for pattern in planning_patterns):
			continue
		lines.append(line)

	return "\n".join(lines)


def _remove_incompatible_metric_lines(text: str) -> str:
	if not text:
		return text

	blocked_metric_markers = ["accuracy", "precision", "recall", "f1", "roc-auc", "auc", "auprc", "classification report", "confusion matrix"]
	cleaned = []
	for line in text.splitlines():
		lowered = line.lower()
		if any(marker in lowered for marker in blocked_metric_markers):
			continue
		cleaned.append(line)
	return "\n".join(cleaned)


def _governor_purge_rl_and_control(text: str, rl_gate: Optional[dict] = None, control_gate: Optional[dict] = None) -> str:
	"""Strip RL/control formalism from final report when gates did not approve them."""
	rl_req = bool((rl_gate or {}).get("rl_required", False))
	ctrl_req = bool((control_gate or {}).get("control_required", False))
	if rl_req and ctrl_req:
		return text or ""
	from validator_authority import enforce_validator_over_generator

	cleaned, _ = enforce_validator_over_generator(
		text or "", rl_required=rl_req, control_required=ctrl_req, topic=""
	)
	return cleaned


def run_final_research_governor(
	report_text: str,
	topic: str,
	plan: str,
	evaluation,
	template_schema: str = "orion-journal-v1",
	strict_domain_lock: bool = True,
	rl_gate: Optional[dict] = None,
	control_gate: Optional[dict] = None,
) -> str:
	"""
	Strict final governor stage: enforce domain purity, metric-task compatibility,
	and compile output into one canonical locked template.
	"""
	locked_template = _lock_template_schema(template_schema)
	_ = locked_template

	current = report_text or ""

	if strict_domain_lock:
		current = _patch_domain_purity(current, topic)

	current = _remove_planning_text(current)
	current = _strip_template_artifacts(current)
	current = _governor_purge_inherited_forecasting_templates(current, topic)
	current = _governor_purge_rl_and_control(current, rl_gate, control_gate)
	if task_invokes_canonical_forecast_math(f"{topic}\n{current}"):
		current = _remove_incompatible_metric_lines(current)
	current = _deduplicate_lines(current)
	current = _remove_duplicate_sections(current)

	domain_controller = build_immutable_domain_controller(topic)
	symbol_registry = create_symbol_registry_for_topic(topic, current)
	current = _apply_global_content_audit(current, evaluation, topic)
	current = _run_auto_consistency_cycle(current, topic)
	max_passes = _governor_max_passes()
	for _ in range(max_passes):
		status = _validate_release_gate(current, topic)
		if status.get("all_passed", False):
			break
		current = _patch_dataset_consistency(current)
		current = _patch_symbol_and_notation(current, topic)
		current = _patch_metric_definitions(current, topic)
		current = _patch_baseline_rule(current, topic)
		current = _ensure_reproducibility_completion(current, topic)
		current = _validate_temporal_logic(current, topic)
		current = _patch_claim_calibration(current)
		current = _patch_domain_purity(current, topic)
		current = _patch_contiguous_nonmonotonic(current, topic)
		current = _final_math_sanity_patch(current, topic)
		current = _strip_template_artifacts(current)
		current = _deduplicate_lines(current)

	canonical_config = extract_canonical_experiment_config(current, topic)
	current = enforce_canonical_registry_and_config(
		current,
		domain_controller,
		canonical_config,
		symbol_registry,
	)

	audit = run_final_consistency_audit(
		current,
		domain_controller,
		canonical_config,
		symbol_registry,
	)
	if not audit.get("all_passed", False):
		current = apply_final_consistency_repairs(
			current,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

	fallback_raw_report = _build_raw_report("", "", plan or "", evaluation, "", topic)
	current = _force_nine_section_structure(current, fallback_raw_report)
	current = _strip_template_artifacts(current)
	current = _deduplicate_lines(current)
	current = _final_compiler_and_sanitization_engine(current, topic)
	current = _governor_purge_inherited_forecasting_templates(current, topic)
	current = _governor_purge_rl_and_control(current, rl_gate, control_gate)
	current = apply_publication_naturalization(
		current,
		topic,
		profile=infer_publication_profile(topic),
	)

	return current


def _strip_template_artifacts(text: str) -> str:
	if not text:
		return text

	patterns = [
		r"\n###\s+Compliance Addendum:[\s\S]*?(?=\n###|\n---|\Z)",
		r"\n###\s+Final Compliance Closure[\s\S]*?(?=\n###|\n---|\Z)",
		r"\n###\s+Score Assurance Addendum[\s\S]*?(?=\n###|\n---|\Z)",
		r"\n.*Quality Completion Block[\s\S]*?(?=\n##\s+\d+\.|\Z)",
		r"\n.*Method Rigor Addendum[\s\S]*?(?=\n##\s+\d+\.|\Z)",
		r"\n.*PSH Formalization Addendum[\s\S]*?(?=\n##\s+\d+\.|\Z)",
		r"\n.*Benchmark Strengthening Addendum[\s\S]*?(?=\n##\s+\d+\.|\Z)",
		r"\n.*Dataset Reproducibility Addendum[\s\S]*?(?=\n##\s+\d+\.|\Z)",
		r"\*Generated by ORION Multi-Agent Research Pipeline\*",
		r"\*Report generated with semantic memory embeddings and strict domain alignment enforcement\*",
		r"#\s*ORION\s+AI\s+RESEARCH\s+REPORT",
	]
	for pattern in patterns:
		text = re.sub(pattern, "", text, flags=re.IGNORECASE)

	text = re.sub(r"\n{3,}", "\n\n", text)
	return text.strip()


def _deduplicate_lines(text: str) -> str:
	if not text:
		return text

	lines = text.splitlines()
	result = []
	seen_norm = set()
	for line in lines:
		norm = re.sub(r"\s+", " ", line.strip().lower())
		if norm and len(norm) > 25 and norm in seen_norm:
			continue
		if norm and len(norm) > 25:
			seen_norm.add(norm)
		result.append(line)
	return "\n".join(result)


def _apply_global_content_audit(report_text: str, evaluation, topic: str = "") -> str:
	"""
	Global compliance guard: ensure mandatory theoretical, benchmarking, reproducibility,
	and calibration elements are present across the full report.
	"""
	if not report_text:
		return report_text

	text = report_text
	lowered = text.lower()

	topic_lower = (topic or "").lower()
	is_air_quality_topic = (
		"air quality" in topic_lower
		or "air pollution" in topic_lower
		or "atmospheric" in topic_lower
		or "pm2.5" in topic_lower
		or "pm10" in topic_lower
		or "aqi" in topic_lower
	)

	if "feasibility score" not in lowered or "reproducibility score" not in lowered:
		text += _score_addendum(evaluation)

	if task_invokes_canonical_forecast_math(topic + "\n" + text):
		if "predictive superiority horizon" not in lowered and "psh" not in lowered:
			text += "\n\n- Predictive Superiority Horizon (PSH) is referenced canonically in Section 4."

	if "atmospheric memory" not in lowered and "autocorrelation" not in lowered and is_air_quality_topic:
		text += "\n\n- Domain-specific note: atmospheric memory validation uses autocorrelation/e-folding diagnostics when physical-neural linkage is claimed."

	if is_air_quality_topic and (("beijing" not in lowered) or ("openaq" not in lowered) or ("era5" not in lowered)):
		text += "\n\n- Dataset note: include Beijing Multi-Site (UCI), OpenAQ, and ERA5 (ECMWF/CDS) where available."
	elif (not is_air_quality_topic) and ("dataset" not in lowered or ("source" not in lowered and "institution" not in lowered)):
		text += "\n\n- Dataset note: include domain-native datasets with explicit source institutions/platforms."

	if is_air_quality_topic and "cmaq" not in lowered and "wrf-chem" not in lowered and "ctm" not in lowered:
		text += "\n\n- Baseline note: include at least one chemistry-informed CTM proxy baseline in air-quality evaluations."
	elif (not is_air_quality_topic) and ("baseline" not in lowered or "deterministic" not in lowered):
		text += "\n\n- Baseline note: use at least one strong domain-appropriate non-trivial baseline with deterministic selection rule."

	if "conservative" not in lowered and "protocol-level" not in lowered and "not a theoretical breakthrough" not in lowered:
		text += "\n\n- Novelty calibration: contributions are framed as protocol-level and evidence-bounded, not as theoretical breakthroughs."

	text = _rewrite_reproducibility_section(text, topic)
	text = _enforce_canonical_definitions_once(text, topic)
	text = _strip_template_artifacts(text)
	text = _deduplicate_lines(text)
	return text


def _extract_domain_profile(topic: str):
	t = (topic or "").lower()
	if any(k in t for k in ["air quality", "air pollution", "atmospheric", "pm2.5", "aqi", "no2", "o3"]):
		return {
			"primary_domain": "Environmental Data Science",
			"sub_domain": "Atmospheric Forecasting",
			"problem_type": "Multi-horizon pollutant forecasting",
			"target_system": "Urban atmospheric pollutant dynamics",
		}
	if any(k in t for k in ["flood", "drainage", "runoff", "hydrology", "hydro"]):
		return {
			"primary_domain": "Urban Hydrology",
			"sub_domain": "Flood Forecasting",
			"problem_type": "Multi-horizon flood state forecasting",
			"target_system": "Urban catchment drainage response",
		}
	return {
		"primary_domain": "Topic-defined domain",
		"sub_domain": "Ontology-derived sub-domain",
		"problem_type": "Benchmark-native evaluation objective (protocol-defined)",
		"target_system": "Mission-scoped target system",
	}


def _split_report_sections(report_text: str):
	parts = re.split(r"\n(?=##\s+\d+\.)", report_text)
	if len(parts) <= 1:
		return [("FULL", report_text)]
	sections = []
	for part in parts:
		header_match = re.search(r"##\s+\d+\.\s+(.+)", part)
		title = header_match.group(1).strip() if header_match else "SECTION"
		sections.append((title, part))
	return sections


def _audit_section(section_text: str, topic: str, domain_profile: dict):
	lowered = (section_text or "").lower()
	issues = []

	if "feasibility score" not in lowered and "reproducibility score" not in lowered and "plan quality" in lowered:
		issues.append("missing_eval_scores")

	if "psh" in lowered or "predictive superiority horizon" in lowered:
		if "=" not in section_text:
			issues.append("missing_psh_equation")
		if "0.05" not in lowered and "alpha" not in lowered and "p <" not in lowered and "p-value" not in lowered:
			issues.append("missing_stat_threshold")
		if "contiguous" not in lowered and "non-monotonic" not in lowered:
			issues.append("missing_non_monotonic_logic")
		if "e_b(" not in lowered and "deterministic baseline" not in lowered and "min" not in lowered:
			issues.append("missing_deterministic_baseline_rule")

	if any(x in lowered for x in ["physical", "physics", "residence time", "atmospheric memory"]):
		if "autocorrelation" not in lowered and "e-folding" not in lowered:
			issues.append("missing_memory_validation")
		if "l_mem" not in lowered and "memory length" not in lowered:
			issues.append("missing_lmem_definition")

	if "baseline" in lowered:
		if "deterministic" not in lowered and "argmin" not in lowered and "e_b" not in lowered:
			issues.append("missing_deterministic_baseline_rule")
		if "diebold" not in lowered and "bootstrap" not in lowered and "confidence interval" not in lowered:
			issues.append("missing_stat_test_ci")

	if "dataset" in lowered or "data" in lowered:
		repro_required = ["source", "span", "resolution", "missing", "split"]
		if sum(1 for item in repro_required if item in lowered) < 3:
			issues.append("missing_repro_fields")

	if any(term in lowered for term in ["first", "unprecedented", "paradigm-shifting"]):
		issues.append("claim_inflation")

	if domain_profile["primary_domain"] == "Urban Hydrology":
		if any(x in lowered for x in ["pm2.5", "aqi", "no2", "o3"]) and "hydrology" not in lowered and "flood" not in lowered:
			issues.append("domain_drift")

	if domain_profile["primary_domain"] == "Environmental Data Science":
		if any(x in lowered for x in ["swmm", "runoff", "drainage"]) and "air" not in lowered and "atmospheric" not in lowered:
			issues.append("domain_drift")

	return issues


def _repair_section(section_title: str, section_text: str, topic: str, domain_profile: dict, issues: list):
	if not issues:
		return section_text

	prompt = f"""
ROLE:
You are ORION RESEARCH GOVERNOR in JOURNAL ACCEPTANCE MODE.

TASK:
Repair ONLY the provided section so it passes strict scientific integrity checks.

DOMAIN LOCK (immutable):
- Primary domain: {domain_profile['primary_domain']}
- Sub-domain: {domain_profile['sub_domain']}
- Problem type: {domain_profile['problem_type']}
- Target system: {domain_profile['target_system']}

TOPIC:
{topic}

ISSUES TO FIX (mandatory):
{", ".join(issues)}

REPAIR RULES:
- Keep section scope/title unchanged.
- Add deterministic baseline rule if missing: E_b(h) = min over eligible baselines at horizon h.
- If PSH mentioned, use canonical definition: maximum contiguous h where E_model(h) < E_b(h) and p_DM(h) < 0.05.
- If PSH mentioned, include formal equation, alpha threshold, CI method, and non-monotonic/contiguous-horizon logic.
- If physical mapping mentioned, use effective memory length from autocorrelation/e-folding validation.
- If memory mapping appears, define L_mem as discrete lag at autocorrelation e-folding time tau.
- Include reproducibility fields when relevant: source, span, resolution, missing-data policy, split strategy.
- Remove inflated claims and use conservative, evidence-aligned language.
- Do not add unrelated domains, datasets, or methods.
- Output only the corrected section text.

SECTION TITLE:
{section_title}

SECTION TEXT:
====================
{section_text}
====================
"""

	config = {
		"temperature": 0.05,
		"top_p": 0.7,
		"top_k": 40,
		"max_output_tokens": 1800,
	}
	try:
		repaired = ask_gemini(prompt=prompt, generation_config=config)
		return repaired if repaired else section_text
	except Exception:
		return section_text


def _run_governance_self_repair(report_text: str, topic: str):
	domain_profile = _extract_domain_profile(topic)
	current = report_text

	for _ in range(2):
		sections = _split_report_sections(current)
		changed = False
		rebuilt = []

		for title, text in sections:
			issues = _audit_section(text, topic, domain_profile)
			if issues:
				new_text = _repair_section(title, text, topic, domain_profile, issues)
				rebuilt.append(new_text)
				changed = changed or (new_text != text)
			else:
				rebuilt.append(text)

		current = "\n".join(rebuilt)
		if not changed:
			break

	return current


def _build_orion_x_raw_report(goal, gap, plan, evaluation, reflection, topic: str = "") -> str:
	"""ORION X 10/10 enterprise 11-section publication scaffold."""
	evaluation_section = _format_evaluation_section(evaluation)
	identity = f"**Topic:** {(topic or 'Not specified').strip()}\n\n{goal or '_Not specified._'}"
	verdict = f"{evaluation_section}\n\n{reflection or ''}".strip()
	return f"""
# Scientific Research Report
---

## 1. Research Identity

{identity}

---

## 2. Problem Definition

{goal or '_Derive from mission ontology and operational constraints._'}

---

## 3. Research Gap

{gap or '_Not specified._'}

---

## 4. Scientific Contribution

{_trim(str(gap or ''), 2400) if gap else '_Contribution assessment pending._'}

---

## 5. Technical Architecture

{plan or '_Not specified._'}

---

## 6. Benchmark Governance

{plan or '_Align benchmarks to mission ontology and forbidden cross-domain metrics._'}

---

## 7. Stress Testing

{reflection or '_OOD, robustness, and failure-mode analysis._'}

---

## 8. Deployment Realism

{_trim(str(plan or ''), 1800) if plan else '_Latency, compute, memory, and edge envelope required._'}

---

## 9. Risk Governance

{reflection or '_Technical, data, safety, and benchmark leakage risks._'}

---

## 10. Reproducibility

- Version control, dataset tracking, seed management, and artifact release checklist required.
- Canonical experiment configuration must remain consistent across sections.

---

## 11. Scientific Verdict

{verdict or '_Novelty realism, saturation assessment, deployment feasibility, publication readiness, operational viability._'}
""".strip()


def _build_raw_report(goal, gap, plan, evaluation, reflection, topic: str = ""):
	"""
	Build a comprehensive journal-style report with strict global structure.
	"""
	try:
		from config.orion_x_orchestration import orion_x_report_format_enabled

		if orion_x_report_format_enabled():
			return _build_orion_x_raw_report(goal, gap, plan, evaluation, reflection, topic)
	except ImportError:
		pass
	evaluation_section = _format_evaluation_section(evaluation)
	theoretical_framework = _extract_theoretical_framework(goal, gap, plan)
	blob = f"{topic}\n{goal}\n{gap}\n{plan}\n{evaluation}\n{reflection}"
	math_block = canonical_math_block(forecasting=task_invokes_canonical_forecast_math(blob))
	return f"""
# Scientific Research Report

---

## 1. Research Goal & Domain Definition

{goal}

---

## 2. Gap Analysis

{gap}

---

## 3. Theoretical Framework

{theoretical_framework}

---

## 4. Mathematical Formulation

{math_block}

---

## 5. Experimental Design

{plan}

---

## 6. Statistical Validation

{evaluation_section}

---

## 7. Risk & Limitations

{reflection}

---

## 8. Reproducibility Statement

- Dataset source: Explicitly name source institution/platform.
- Time span: Explicitly provide start and end period.
- Temporal resolution: Use one canonical value.
- Missing-data policy: Use one canonical rule.
- Split strategy: Use one canonical protocol.
- Statistical test configuration: Name test and significance threshold.

---

## 9. Conclusion

- Summarize contribution conservatively.
- Distinguish evidence-supported claims from open uncertainties.

""".strip()


def _finalize_structured_report(
	raw_report: str,
	evaluation,
	topic: str,
	plan: str,
	template_schema: str,
	strict_domain_lock: bool,
	rl_gate: Optional[dict] = None,
	control_gate: Optional[dict] = None,
	ranked_refs: Optional[list] = None,
) -> str:
	"""Deterministic finalize: audit patches + optional single governor (no Gemini)."""
	final_report = raw_report
	final_report = _apply_global_content_audit(final_report, evaluation, topic)
	final_report = _enforce_release_gate(final_report, topic)

	domain_controller = build_immutable_domain_controller(topic)
	symbol_registry = create_symbol_registry_for_topic(topic, final_report)
	canonical_config = extract_canonical_experiment_config(final_report, topic)

	final_report = enforce_canonical_registry_and_config(
		final_report,
		domain_controller,
		canonical_config,
		symbol_registry,
	)

	audit = run_final_consistency_audit(
		final_report,
		domain_controller,
		canonical_config,
		symbol_registry,
	)
	if not audit.get("all_passed", False):
		final_report = apply_final_consistency_repairs(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

	final_report = _force_nine_section_structure(final_report, raw_report)
	if _governor_runs_in_generate_report():
		final_report = run_final_research_governor(
			final_report,
			topic,
			plan,
			evaluation,
			template_schema,
			strict_domain_lock,
			rl_gate,
			control_gate,
		)
	try:
		from report.ieee_references import append_references_if_missing

		final_report = append_references_if_missing(final_report, ranked_refs)
	except ImportError:
		pass
	return final_report


def generate_report(
	goal,
	gap,
	plan,
	evaluation,
	reflection,
	topic: str = "",
	strict_domain_lock: bool = True,
	template_schema: str = "orion-journal-v1",
	rl_gate: Optional[dict] = None,
	control_gate: Optional[dict] = None,
	ranked_refs: Optional[list] = None,
):
	"""
	Generate a top-tier, publication-ready research report from pipeline outputs.
	
	Args:
		goal: Research goal and domain definition from goal agent
		gap: Gap analysis and novelty assessment from gap agent
		plan: Methodological blueprint from planner agent
		evaluation: Quality evaluation from evaluation agent
		reflection: Critical reflection from reflection agent
		topic: Original research topic
		strict_domain_lock: If True, apply refinement to ensure clarity and domain alignment
	
	Returns:
		Formatted research report (markdown)
	"""
	raw_report = _build_raw_report(goal, gap, plan, evaluation, reflection, topic)
	template_schema = _lock_template_schema(template_schema)

	if _report_fast_path_enabled() and not _ENABLE_REPORT_REFINEMENT:
		return _finalize_structured_report(
			raw_report,
			evaluation,
			topic,
			plan,
			template_schema,
			strict_domain_lock,
			rl_gate,
			control_gate,
			ranked_refs,
		)

	if not strict_domain_lock:
		domain_controller = build_immutable_domain_controller(topic)
		symbol_registry = create_symbol_registry_for_topic(topic, raw_report)

		final_report = _apply_global_content_audit(raw_report, evaluation, topic)
		final_report = _run_auto_consistency_cycle(final_report, topic)

		canonical_config = extract_canonical_experiment_config(final_report, topic)
		final_report = enforce_canonical_registry_and_config(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		audit = run_final_consistency_audit(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)
		if not audit.get("all_passed", False):
			final_report = apply_final_consistency_repairs(
				final_report,
				domain_controller,
				canonical_config,
				symbol_registry,
			)

		final_report = _force_nine_section_structure(final_report, raw_report)
		canonical_config = extract_canonical_experiment_config(final_report, topic)
		final_report = enforce_canonical_registry_and_config(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		final_report = run_final_research_governor(
			final_report,
			topic,
			plan,
			evaluation,
			template_schema,
			strict_domain_lock,
		)
		return final_report

	try:
		if not _ENABLE_REPORT_REFINEMENT:
			return _finalize_structured_report(
				raw_report,
				evaluation,
				topic,
				plan,
				template_schema,
				strict_domain_lock,
				rl_gate,
				control_gate,
				ranked_refs,
			)

		prompt = f"""
{strict_mode_block(topic)}

ROLE:
You are a senior research editor and academic writing expert with expertise in AI/ML research publication.
TASK:
Refine and elevate the research report to top-tier publication quality while maintaining all technical depth and accuracy.
PUBLICATION STYLE:
- Adopt a {infer_publication_profile(topic)} profile with domain-native scientific narration.
- Keep governance and orchestration mechanics invisible in the visible manuscript.
-
REQUIREMENTS FOR TOP-TIER QUALITY:

1. **Structure & Organization:**
	- Maintain exactly nine sections in this order:
	  1) Research Goal & Domain Definition
	  2) Gap Analysis
	  3) Theoretical Framework
	  4) Mathematical Formulation
	  5) Experimental Design
	  6) Statistical Validation
	  7) Risk & Limitations
	  8) Reproducibility Statement
	  9) Conclusion
	- Use clear hierarchical headings and logical flow
	- Add bullet points and numbered lists for readability
	- Include transition sentences between major sections

2. **Clarity & Language:**
	- Use precise, professional academic language
	- Avoid jargon; when technical terms are necessary, briefly contextualize them
	- Write in clear, concise sentences (prefer active voice)
	- Explain complex concepts with concrete examples where helpful

3. **Scientific Rigor:**
	- Keep all claims conservative and evidence-based
	- Every methodology must have explicit justification tied to gaps or literature
	- Quantify where possible (e.g., "3 years of data", "384-dimensional embeddings")
	- Acknowledge limitations and uncertainties transparently
	- If feasibility/reproducibility scores are low but protocol detail is high, explicitly note this as a likely scoring calibration/coverage limitation rather than a plan weakness
	- If PSH appears, define it mathematically and distinguish it from generic forecast skill decay curves
	- If PSH appears, enforce canonical contiguous-horizon definition with alpha = 0.05 and deterministic E_b(h)
	- If physical-neural linkage appears, include atmospheric memory validation (autocorrelation/e-folding analysis) and avoid residence-time-only reasoning
	- If memory terms appear, define L_mem as the discrete lag corresponding to autocorrelation e-folding time tau

4. **Domain Alignment:**
	- Keep ALL content strictly aligned to topic: "{topic}"
	- Remove any unrelated methods or domain drift
	- For air quality/pollution topics: prioritize LSTM/GRU, XGBoost, TCN/TFT unless explicitly justified
	- Do not introduce frameworks (e.g., GIMS, Mul-GAD, graph methods) without clear evidence
	- Do not frame architecture choice as driven by pollutant chemical stability alone; include meteorological coupling and temporal/emission context in hypothesis logic

5. **Methodology Transparency:**
	- For each proposed model/framework, include:
	  * Clear justification (why this method for this problem?)
	  * Evidence basis (which gap does it address?)
	  * Expected advantage (what improvement over baselines?)
	- Specify evaluation metrics, datasets, and validation strategies
	- Describe hyperparameters and training procedures
	- Explicitly list datasets and source institutions/platforms (name at least 3 if available)
	- For air quality topics, prefer explicit naming of: Beijing Multi-Site (UCI), OpenAQ, ERA5 (ECMWF/CDS), and optionally EPA AirNow when relevant
	- Include at least one stronger atmospheric baseline beyond persistence (e.g., CMAQ/WRF-Chem proxy or chemistry-informed proxy)

6. **Actionability:**
	- Make recommendations concrete and sequenced
	- Specify next steps with clear priorities
	- Include risk mitigation strategies
	- Consider practical constraints (compute, data availability)

7. **Professional Polish:**
	- Fix any grammatical issues or awkward phrasing
	- Ensure consistent terminology throughout
	- Remove redundancy while preserving completeness
	- Format for easy reading (proper spacing, lists, emphasis)

STRICT PROHIBITIONS:
- Do NOT invent datasets, methods, or results not in the input
- Do NOT add citations or references (keep generic)
- Do NOT change numerical values or evaluation scores
- Do NOT reduce technical depth in pursuit of brevity
- Do NOT introduce your own opinions or speculations
- Do NOT overstate novelty; frame contributions as protocol-level unless empirical differentiation is clearly provided
INPUT REPORT:
====================
{raw_report}

OUTPUT:
Provide the refined report in markdown format, maintaining the exact section structure but with significantly enhanced clarity, professionalism, and actionability.
====================
"""

		generation_config = {
			"temperature": 0.1,
			"top_p": 0.7,
			"top_k": 40,
			"max_output_tokens": 3000,
		}
		refined = ask_gemini(prompt=prompt, generation_config=generation_config)
		final_report = refined if refined else raw_report
		final_report = _apply_global_content_audit(final_report, evaluation, topic)
		final_report = _enforce_release_gate(final_report, topic)

		domain_controller = build_immutable_domain_controller(topic)
		symbol_registry = create_symbol_registry_for_topic(topic, final_report)
		canonical_config = extract_canonical_experiment_config(final_report, topic)

		final_report = enforce_canonical_registry_and_config(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		audit = run_final_consistency_audit(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)
		if not audit.get("all_passed", False):
			final_report = apply_final_consistency_repairs(
				final_report,
				domain_controller,
				canonical_config,
				symbol_registry,
			)

		final_report = _force_nine_section_structure(final_report, raw_report)
		canonical_config = extract_canonical_experiment_config(final_report, topic)
		final_report = enforce_canonical_registry_and_config(
			final_report,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		final_report = run_final_research_governor(
			final_report,
			topic,
			plan,
			evaluation,
			template_schema,
			strict_domain_lock,
		)
		final_report = apply_publication_naturalization(
			final_report,
			topic,
			profile=infer_publication_profile(topic),
		)
		return final_report
	except Exception:
		fallback = _apply_global_content_audit(raw_report, evaluation, topic)
		fallback = _enforce_release_gate(fallback, topic)

		domain_controller = build_immutable_domain_controller(topic)
		symbol_registry = create_symbol_registry_for_topic(topic, fallback)
		canonical_config = extract_canonical_experiment_config(fallback, topic)

		fallback = enforce_canonical_registry_and_config(
			fallback,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		audit = run_final_consistency_audit(
			fallback,
			domain_controller,
			canonical_config,
			symbol_registry,
		)
		if not audit.get("all_passed", False):
			fallback = apply_final_consistency_repairs(
				fallback,
				domain_controller,
				canonical_config,
				symbol_registry,
			)

		fallback = _force_nine_section_structure(fallback, raw_report)
		canonical_config = extract_canonical_experiment_config(fallback, topic)
		fallback = enforce_canonical_registry_and_config(
			fallback,
			domain_controller,
			canonical_config,
			symbol_registry,
		)

		fallback = run_final_research_governor(
			fallback,
			topic,
			plan,
			evaluation,
			template_schema,
			strict_domain_lock,
		)
		fallback = apply_publication_naturalization(
			fallback,
			topic,
			profile=infer_publication_profile(topic),
		)
		return fallback
