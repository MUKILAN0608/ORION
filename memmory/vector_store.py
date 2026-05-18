import hashlib
import importlib
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional

def _safe_load_dotenv() -> None:
	try:
		dotenv_module = importlib.import_module("dotenv")
		dotenv_module.load_dotenv()
	except Exception:
		pass


_safe_load_dotenv()
logger = logging.getLogger("orion.memory")


try:
	pinecone_module = importlib.import_module("pinecone")
	Pinecone = getattr(pinecone_module, "Pinecone", None)
	ServerlessSpec = getattr(pinecone_module, "ServerlessSpec", None)
except Exception:
	Pinecone = None
	ServerlessSpec = None


_PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "").strip()
_PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "orion-research-memory").strip()
_PINECONE_NAMESPACE = os.getenv("PINECONE_NAMESPACE", "default").strip()
_PINECONE_DIMENSION = int(os.getenv("PINECONE_DIMENSION", "384"))
_PINECONE_METRIC = os.getenv("PINECONE_METRIC", "cosine").strip()
_PINECONE_CLOUD = os.getenv("PINECONE_CLOUD", "aws").strip()
_PINECONE_REGION = os.getenv("PINECONE_REGION", "us-east-1").strip()
_MEMORY_SCOPE = os.getenv("ORION_MEMORY_SCOPE", "shared").strip().lower()
_DEFAULT_USER_ID = os.getenv("ORION_USER_ID", os.getenv("USERNAME", "local-user")).strip()
_MEMORY_MIN_SIMILARITY = float(os.getenv("ORION_MEMORY_MIN_SIMILARITY", "0.80"))
_ENABLE_SEMANTIC_EMBEDDING = os.getenv("ORION_ENABLE_SEMANTIC_EMBEDDING", "false").strip().lower() in {"1", "true", "yes", "on"}
_STRICT_TOPIC_SCOPE_FILTER = os.getenv("ORION_STRICT_TOPIC_SCOPE_FILTER", "true").strip().lower() in {"1", "true", "yes", "on"}

_client = None
_index = None
_disabled_reason = ""
_embedding_model = None
_semantic_disabled_reason = ""


def _normalize_semantic_error(exc: Exception) -> str:
	message = str(exc).strip() or exc.__class__.__name__
	lower = message.lower()
	if "pretrainedmodel" in lower or "sentence-transformers" in lower or "transformers" in lower:
		return (
			f"{message}. Likely dependency mismatch between sentence-transformers and transformers. "
			"Install pinned dependencies from requirements.txt."
		)
	if "no module named" in lower:
		return f"{message}. Install missing packages from requirements.txt."
	return message


def _sanitize_namespace_token(value: str) -> str:
	cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", (value or "").strip().lower())
	return cleaned[:64].strip("-") or "local-user"


def _resolve_namespace(user_id: Optional[str] = None) -> str:
	if _MEMORY_SCOPE == "shared":
		return _PINECONE_NAMESPACE

	resolved_user = _sanitize_namespace_token(user_id or _DEFAULT_USER_ID)
	return f"user-{resolved_user}"


def _compact_text(text: str, max_len: int = 1200) -> str:
	if not text:
		return ""
	value = re.sub(r"\s+", " ", str(text)).strip()
	if len(value) <= max_len:
		return value
	return value[: max_len - 3] + "..."


def _resolve_domain_tag(topic: str) -> str:
	lowered = (topic or "").lower()
	if any(token in lowered for token in ["air quality", "air pollution", "atmospheric", "pm2.5", "pm10", "aqi", "no2", "o3"]):
		return "environmental-data-science::atmospheric-forecasting"
	if any(token in lowered for token in ["flood", "hydrology", "drainage", "runoff"]):
		return "urban-hydrology::flood-forecasting"
	return "topic-defined-domain::topic-defined-sub-domain"


def _extract_topic_anchor(topic: str) -> str:
	content = (topic or "").strip()
	if not content:
		return ""
	match = re.search(r"(?im)^topic:\s*(.+)$", content)
	if match:
		return match.group(1).strip().lower()
	first_line = content.splitlines()[0].strip().lower()
	return first_line


def _resolve_topic_scope(topic: str) -> str:
	anchor = _extract_topic_anchor(topic)
	if not anchor:
		return "topic-scope::unknown"
	digest = hashlib.sha1(anchor.encode("utf-8")).hexdigest()[:16]
	return f"topic-scope::{digest}"


def _load_semantic_embedding_model():
	global _embedding_model, _semantic_disabled_reason
	if _embedding_model is not None:
		return _embedding_model
	if _semantic_disabled_reason:
		return None
	if not _ENABLE_SEMANTIC_EMBEDDING:
		_semantic_disabled_reason = "ORION_ENABLE_SEMANTIC_EMBEDDING is disabled for low-latency mode"
		return None

	model_name = os.getenv("ORION_EMBEDDING_MODEL", "all-MiniLM-L6-v2").strip() or "all-MiniLM-L6-v2"

	try:
		sentence_transformers = importlib.import_module("sentence_transformers")
		SentenceTransformer = getattr(sentence_transformers, "SentenceTransformer", None)
		if SentenceTransformer is None:
			_semantic_disabled_reason = "SentenceTransformer class unavailable"
			logger.warning("Semantic embedding fallback: %s", _semantic_disabled_reason)
			return None

		_embedding_model = SentenceTransformer(model_name)
		logger.info("Semantic embedding enabled with model: %s", model_name)
		return _embedding_model
	except Exception as exc:
		_semantic_disabled_reason = _normalize_semantic_error(exc)
		logger.warning("Semantic embedding unavailable, using deterministic fallback: %s", _semantic_disabled_reason)
		return None


def _embed_text(text: str, dimension: Optional[int] = None) -> List[float]:
	"""
	Semantic-first embedding used for Pinecone storage/query.
	Falls back to deterministic embedding if semantic model is unavailable.
	"""
	if dimension is None:
		dimension = int(_PINECONE_DIMENSION)
	if not text:
		text = "empty"

	semantic_model = _load_semantic_embedding_model()
	if semantic_model is not None:
		try:
			vector = semantic_model.encode([text], normalize_embeddings=True)[0]
			vector_list = [float(v) for v in vector]
			if len(vector_list) == dimension:
				return vector_list
			if len(vector_list) > dimension:
				return vector_list[:dimension]
			return vector_list + [0.0] * (dimension - len(vector_list))
		except Exception as exc:
			logger.warning("Semantic embedding failed for text; using deterministic fallback: %s", exc)

	values = [0.0] * dimension
	tokens = text.lower().split()
	for token in tokens:
		digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
		index = int(digest[:8], 16) % dimension
		sign = 1.0 if (int(digest[8:10], 16) % 2 == 0) else -1.0
		values[index] += sign

	norm = sum(v * v for v in values) ** 0.5
	if norm == 0:
		return values

	return [v / norm for v in values]


def _get_index():
	global _client, _index, _disabled_reason, _PINECONE_DIMENSION

	if _index is not None:
		return _index
	if _disabled_reason:
		return None

	if Pinecone is None:
		_disabled_reason = "pinecone package is not installed"
		logger.warning("Memory fallback active: %s", _disabled_reason)
		return None

	if not _PINECONE_API_KEY:
		_disabled_reason = "PINECONE_API_KEY is not configured"
		logger.warning("Memory fallback active: %s", _disabled_reason)
		return None

	try:
		_client = Pinecone(api_key=_PINECONE_API_KEY)

		existing = _client.list_indexes().names()
		if _PINECONE_INDEX_NAME not in existing:
			if ServerlessSpec is None:
				_disabled_reason = "ServerlessSpec unavailable in Pinecone SDK"
				logger.warning("Memory fallback active: %s", _disabled_reason)
				return None

			_client.create_index(
				name=_PINECONE_INDEX_NAME,
				dimension=_PINECONE_DIMENSION,
				metric=_PINECONE_METRIC,
				spec=ServerlessSpec(cloud=_PINECONE_CLOUD, region=_PINECONE_REGION),
			)
			logger.info("Created Pinecone index: %s", _PINECONE_INDEX_NAME)
		else:
			# Auto-align local embedding dimension to the existing remote index
			# to prevent query/upsert failures (e.g., 384 vs 1024 mismatches).
			try:
				desc = _client.describe_index(_PINECONE_INDEX_NAME)
				remote_dim = None
				if isinstance(desc, dict):
					remote_dim = desc.get("dimension")
				else:
					remote_dim = getattr(desc, "dimension", None)
				if isinstance(remote_dim, int) and remote_dim > 0 and remote_dim != _PINECONE_DIMENSION:
					logger.warning(
						"Auto-adjusting embedding dimension from %s to remote index dimension %s",
						_PINECONE_DIMENSION,
						remote_dim,
					)
					_PINECONE_DIMENSION = int(remote_dim)
			except Exception as desc_exc:
				logger.warning("Could not verify Pinecone index dimension; using configured value: %s", desc_exc)

		_index = _client.Index(_PINECONE_INDEX_NAME)
		logger.info("Pinecone memory enabled with index: %s", _PINECONE_INDEX_NAME)
		return _index

	except Exception as exc:
		_disabled_reason = str(exc)
		logger.warning("Memory fallback active: %s", _disabled_reason)
		return None


def store_research_cycle(
	topic: str,
	report: str,
	plan: str,
	evaluation: Any,
	literature_summary: str = "",
	gap_dossier: str = "",
	user_id: Optional[str] = None,
):
	"""
	Persist one research cycle to Pinecone when available.
	"""
	index = _get_index()
	if index is None:
		return False

	namespace = _resolve_namespace(user_id)

	try:
		domain_tag = _resolve_domain_tag(topic)
		text_blob = (
			f"topic: {topic}\n\n"
			f"literature_summary:\n{literature_summary}\n\n"
			f"gap_dossier:\n{gap_dossier}\n\n"
			f"plan:\n{plan}"
		)
		vector = _embed_text(text_blob)

		vector_id = f"cycle-{int(time.time())}-{hashlib.md5(topic.encode('utf-8')).hexdigest()[:8]}"
		metadata: Dict[str, Any] = {
			"topic": _compact_text(topic, 1200),
			"plan": _compact_text(plan, 1800),
			"literature_summary": _compact_text(literature_summary, 2000),
			"gap_dossier": _compact_text(gap_dossier, 1600),
			"evaluation": _compact_text(str(evaluation), 1200),
			"report": _compact_text(report, 900),
			"user_id": (user_id or _DEFAULT_USER_ID)[:200],
			"domain_tag": domain_tag,
			"topic_scope": _resolve_topic_scope(topic),
			"stored_at": int(time.time()),
		}

		index.upsert(
			vectors=[
				{
					"id": vector_id,
					"values": vector,
					"metadata": metadata,
				}
			],
			namespace=namespace,
		)
		return True
	except Exception as exc:
		logger.warning("Memory store failed: %s", exc)
		return False


def retrieve_context(topic: str, top_k: int = 3, user_id: Optional[str] = None, domain_tag: Optional[str] = None) -> str:
	"""
	Retrieve related historical context from Pinecone when available.
	"""
	index = _get_index()
	if index is None:
		return ""

	namespace = _resolve_namespace(user_id)
	resolved_domain_tag = (domain_tag or _resolve_domain_tag(topic)).strip()
	resolved_topic_scope = _resolve_topic_scope(topic)

	try:
		query_vector = _embed_text(topic)
		query_kwargs: Dict[str, Any] = {
			"vector": query_vector,
			"top_k": top_k,
			"include_metadata": True,
			"namespace": namespace,
		}
		if resolved_domain_tag:
			if _STRICT_TOPIC_SCOPE_FILTER:
				query_kwargs["filter"] = {
					"$and": [
						{"domain_tag": {"$eq": resolved_domain_tag}},
						{"topic_scope": {"$eq": resolved_topic_scope}},
					]
				}
			else:
				query_kwargs["filter"] = {"domain_tag": {"$eq": resolved_domain_tag}}
		result = index.query(**query_kwargs)

		matches = getattr(result, "matches", None) or []
		if not matches:
			return ""

		chunks = []
		for match in matches:
			score = getattr(match, "score", 0.0) or 0.0
			if float(score) < _MEMORY_MIN_SIMILARITY:
				continue

			metadata = getattr(match, "metadata", {}) or {}
			if resolved_domain_tag and metadata.get("domain_tag") != resolved_domain_tag:
				continue
			if _STRICT_TOPIC_SCOPE_FILTER and metadata.get("topic_scope") != resolved_topic_scope:
				continue
			old_topic = _compact_text(metadata.get("topic", ""), 250)
			old_literature = _compact_text(metadata.get("literature_summary", ""), 700)
			old_gap = _compact_text(metadata.get("gap_dossier", ""), 500)
			old_plan = _compact_text(metadata.get("plan", ""), 450)

			if old_topic or old_literature or old_gap or old_plan:
				chunks.append(
					"\n".join([
						f"Past Topic: {old_topic}",
						f"Past Literature Signals: {old_literature or 'Not available'}",
						f"Past Gap Signals: {old_gap or 'Not available'}",
						f"Prior Solution Direction: {old_plan or 'Not available'}",
					])
				)

		return "\n\n".join(chunks).strip()
	except Exception as exc:
		logger.warning("Memory retrieval failed: %s", exc)
		return ""


def embed_memory_text(text: str) -> List[float]:
	"""Public embedding hook for ORION semantic memory episodes (same space as cycles)."""
	return _embed_text(text)


def upsert_semantic_memory_vector(
	vector_id: str,
	text_for_embedding: str,
	metadata: Dict[str, Any],
	user_id: Optional[str] = None,
	*,
	topic_for_scope: Optional[str] = None,
) -> bool:
	"""
	Upsert a semantic-memory episode vector into the same Pinecone index as research cycles.

	Metadata is merged with domain_tag / topic_scope so retrieve_context filters remain consistent.
	"""
	index = _get_index()
	if index is None:
		return False
	anchor = (topic_for_scope or metadata.get("topic") or "").strip()
	if not anchor:
		anchor = str(metadata.get("topic", ""))[:200]
	namespace = _resolve_namespace(user_id)
	try:
		vector = _embed_text(text_for_embedding)
		meta = dict(metadata or {})
		meta.setdefault("memory_kind", "orion_semantic_episode")
		if anchor:
			meta.setdefault("domain_tag", _resolve_domain_tag(anchor))
			meta.setdefault("topic_scope", _resolve_topic_scope(anchor))
		# Pinecone metadata size limits — trim large values
		for k in list(meta.keys()):
			v = meta[k]
			if isinstance(v, str) and len(v) > 36000:
				meta[k] = v[:35997] + "..."
		index.upsert(vectors=[{"id": vector_id[:512], "values": vector, "metadata": meta}], namespace=namespace)
		return True
	except Exception as exc:
		logger.warning("Semantic memory upsert failed: %s", exc)
		return False


def get_pinecone_memory_status() -> Dict[str, Any]:
	"""SRE status for L0 validated scientific memory (no writes)."""
	out: Dict[str, Any] = {
		"available": bool(_PINECONE_API_KEY),
		"index_name": _PINECONE_INDEX_NAME,
		"namespace_mode": _MEMORY_SCOPE,
		"default_namespace": _PINECONE_NAMESPACE,
		"dimension": _PINECONE_DIMENSION,
		"semantic_embeddings": _ENABLE_SEMANTIC_EMBEDDING,
		"index_ready": False,
		"disabled_reason": _disabled_reason or None,
	}
	if not _PINECONE_API_KEY:
		out["disabled_reason"] = out["disabled_reason"] or "PINECONE_API_KEY not set"
		return out
	idx = _get_index()
	out["index_ready"] = idx is not None
	if not out["index_ready"] and _disabled_reason:
		out["disabled_reason"] = _disabled_reason
	return out
