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

_DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
_MODEL_CANDIDATES = [
	_DEFAULT_MODEL,
	"gemini-3-flash-preview",
	"gemini-2.5-flash",
	"gemini-2.0-flash",
	"gemini-flash-latest",
	"gemini-flash-lite-latest",
	"gemini-pro-latest",
	"gemini-2.0-flash",
	"gemini-1.5-flash",
	"gemini-1.5-pro",
]
_DEFAULT_CONFIG: Dict[str, Any] = {
	"temperature": 0.2,
	"top_p": 0.9,
	"top_k": 40,
	"max_output_tokens": 1200,
}

_is_configured = False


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
	_ensure_configured()

	merged_config = dict(_DEFAULT_CONFIG)
	if generation_config:
		merged_config.update(generation_config)

	ordered_models = [model_name] if model_name else []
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
			)

			text = getattr(response, "text", None)
			if text and str(text).strip():
				return str(text).strip()

		except Exception as exc:
			last_error = exc
			continue

	if last_error:
		raise RuntimeError(f"Gemini request failed for all candidate models: {last_error}")
	raise RuntimeError("Gemini returned an empty response.")
