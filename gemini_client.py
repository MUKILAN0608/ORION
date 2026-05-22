import os
import importlib
import warnings
from typing import Any, Dict, Optional

genai = None


def _safe_load_dotenv() -> None:
	try:
		dotenv_module = importlib.import_module("dotenv")
		dotenv_module.load_dotenv()
	except Exception:
		pass


_safe_load_dotenv()

warnings.filterwarnings(
	"ignore",
	message=r"All support for the `google\.generativeai` package has ended.*",
	category=FutureWarning,
)
warnings.simplefilter("ignore", FutureWarning)

_DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
_GEMINI_REQUEST_TIMEOUT_SECONDS = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "45"))
_MODEL_CANDIDATES = [
	_DEFAULT_MODEL,
	"gemini-2.0-flash",
	"gemini-flash-latest",
	"gemini-flash-lite-latest",
	"gemini-2.5-flash",
	"gemini-1.5-flash",
]
_DEFAULT_CONFIG: Dict[str, Any] = {
	"temperature": 0.2,
	"top_p": 0.9,
	"top_k": 40,
	"max_output_tokens": 1200,
}

_is_configured = False
_preferred_model_name: Optional[str] = None


def _ensure_configured() -> None:
	global _is_configured, genai
	if _is_configured:
		return

	if genai is None:
		try:
			genai = importlib.import_module("google.generativeai")
		except Exception as exc:
			raise RuntimeError(
				"google-generativeai is not installed. Run: pip install google-generativeai"
			) from exc

	api_key = os.getenv("GEMINI_API_KEY", "").strip()
	if not api_key:
		raise RuntimeError(
			"GEMINI_API_KEY is not set. Add it to your .env file before running ORION."
		)

	genai.configure(api_key=api_key)
	_is_configured = True


def ask_gemini(
	prompt: str,
	generation_config: Optional[Dict[str, Any]] = None,
	model_name: Optional[str] = None,
) -> str:
	"""
	Centralized Gemini text generation helper used by all agents.
	"""
	global _preferred_model_name
	_ensure_configured()

	merged_config = dict(_DEFAULT_CONFIG)
	if generation_config:
		merged_config.update(generation_config)

	ordered_models = []
	if model_name:
		ordered_models.append(model_name)
	elif _preferred_model_name:
		ordered_models.append(_preferred_model_name)
	for candidate in _MODEL_CANDIDATES:
		if candidate and candidate not in ordered_models:
			ordered_models.append(candidate)

	last_error: Optional[Exception] = None

	def _normalize_model_name(name: str) -> str:
		candidate = (name or "").strip()
		if not candidate:
			return candidate
		if candidate.startswith("models/"):
			return candidate
		return f"models/{candidate}"

	for candidate in ordered_models:
		try:
			model = genai.GenerativeModel(_normalize_model_name(candidate))
			response = model.generate_content(
				prompt,
				generation_config=merged_config,
				request_options={"timeout": _GEMINI_REQUEST_TIMEOUT_SECONDS},
			)

			text = getattr(response, "text", None)
			if text and str(text).strip():
				_preferred_model_name = candidate
				return str(text).strip()

		except Exception as exc:
			last_error = exc
			continue

	if last_error:
		msg = f"Gemini request failed for all candidate models: {last_error}"
		if _gemini_soft_fail_enabled():
			return f"[ORION Gemini fallback — {last_error}]"
		raise RuntimeError(msg)
	if _gemini_soft_fail_enabled():
		return "[ORION Gemini fallback — empty response from all candidate models]"
	raise RuntimeError("Gemini returned an empty response.")


def _gemini_soft_fail_enabled() -> bool:
	"""When true, return a tagged fallback string instead of raising (keeps pipeline alive)."""
	return os.getenv("ORION_GEMINI_SOFT_FAIL", "true").strip().lower() in {"1", "true", "yes", "on"}


def gemini_api_status() -> Dict[str, Any]:
	"""Quick probe for startup / pipeline preflight (tries model candidates)."""
	global _preferred_model_name
	try:
		_ensure_configured()
	except Exception as exc:
		return {"ok": False, "error": str(exc)}

	def _normalize_model_name(name: str) -> str:
		candidate = (name or "").strip()
		if not candidate:
			return candidate
		if candidate.startswith("models/"):
			return candidate
		return f"models/{candidate}"

	ordered: list[str] = []
	if _preferred_model_name:
		ordered.append(_preferred_model_name)
	for candidate in _MODEL_CANDIDATES:
		if candidate and candidate not in ordered:
			ordered.append(candidate)

	last_error = "no models configured"
	for model in ordered:
		try:
			model_obj = genai.GenerativeModel(_normalize_model_name(model))
			model_obj.generate_content(
				"Reply with OK only.",
				generation_config={"max_output_tokens": 8},
				request_options={"timeout": 12},
			)
			_preferred_model_name = model
			return {"ok": True, "model": model}
		except Exception as exc:
			last_error = str(exc)

	msg = last_error
	return {
		"ok": False,
		"error": msg,
		"models_tried": ordered,
		"leaked_key": "leaked" in msg.lower(),
	}
