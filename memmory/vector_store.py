import hashlib
import importlib
import logging
import os
import time
from typing import Any, Dict, List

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

_client = None
_index = None
_disabled_reason = ""


def _embed_text(text: str, dimension: int = _PINECONE_DIMENSION) -> List[float]:
	"""
	Lightweight deterministic embedding used for Pinecone storage/query.
	"""
	if not text:
		text = "empty"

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
	global _client, _index, _disabled_reason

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

		_index = _client.Index(_PINECONE_INDEX_NAME)
		logger.info("Pinecone memory enabled with index: %s", _PINECONE_INDEX_NAME)
		return _index

	except Exception as exc:
		_disabled_reason = str(exc)
		logger.warning("Memory fallback active: %s", _disabled_reason)
		return None


def store_research_cycle(topic: str, report: str, plan: str, evaluation: Any):
	"""
	Persist one research cycle to Pinecone when available.
	"""
	index = _get_index()
	if index is None:
		return False

	try:
		text_blob = f"topic: {topic}\n\nplan:\n{plan}\n\nreport:\n{report}"
		vector = _embed_text(text_blob)

		vector_id = f"cycle-{int(time.time())}-{hashlib.md5(topic.encode('utf-8')).hexdigest()[:8]}"
		metadata: Dict[str, Any] = {
			"topic": topic[:4000],
			"plan": str(plan)[:4000],
			"report": str(report)[:4000],
			"evaluation": str(evaluation)[:4000],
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
			namespace=_PINECONE_NAMESPACE,
		)
		return True
	except Exception as exc:
		logger.warning("Memory store failed: %s", exc)
		return False


def retrieve_context(topic: str, top_k: int = 3) -> str:
	"""
	Retrieve related historical context from Pinecone when available.
	"""
	index = _get_index()
	if index is None:
		return ""

	try:
		query_vector = _embed_text(topic)
		result = index.query(
			vector=query_vector,
			top_k=top_k,
			include_metadata=True,
			namespace=_PINECONE_NAMESPACE,
		)

		matches = getattr(result, "matches", None) or []
		if not matches:
			return ""

		chunks = []
		for match in matches:
			metadata = getattr(match, "metadata", {}) or {}
			old_topic = metadata.get("topic", "")
			old_plan = metadata.get("plan", "")
			old_eval = metadata.get("evaluation", "")
			if old_topic or old_plan or old_eval:
				chunks.append(
					f"Topic: {old_topic}\nPlan: {old_plan}\nEvaluation: {old_eval}"
				)

		return "\n\n".join(chunks).strip()
	except Exception as exc:
		logger.warning("Memory retrieval failed: %s", exc)
		return ""
