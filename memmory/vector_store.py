"""
ORION COGNITIVE MEMORY SYSTEM
================================================
Memory Types:
1. Working Memory  (short reasoning buffer)
2. Episodic Memory (experiment history)
3. Semantic Memory (knowledge abstraction)
4. Vector Memory   (persistent retrieval)
5. Curiosity Engine (auto research exploration)
================================================
"""

import os
import json
import time
import logging
import threading
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIG
# ============================================================
logger = logging.getLogger("orion.memory")

BASE_PATH = "memory/"
FAISS_PATH = BASE_PATH + "faiss.index"
VECTOR_META = BASE_PATH + "vector_meta.json"
EPISODIC_PATH = BASE_PATH + "episodic.json"
SEMANTIC_PATH = BASE_PATH + "semantic.json"

DIM = 384
TOP_K = 3
WORKING_MEMORY_LIMIT = 5

os.makedirs(BASE_PATH, exist_ok=True)


# ============================================================
# MODEL
# ============================================================
model = SentenceTransformer("all-MiniLM-L6-v2")
lock = threading.Lock()


def embed(text):
    return np.array(model.encode([text])).astype("float32")


# ============================================================
# VECTOR MEMORY (LONG TERM)
# ============================================================
if os.path.exists(FAISS_PATH):
    index = faiss.read_index(FAISS_PATH)
else:
    index = faiss.IndexFlatL2(DIM)

vector_store = json.load(open(VECTOR_META)) if os.path.exists(VECTOR_META) else []


def persist_vector():
    faiss.write_index(index, FAISS_PATH)
    json.dump(vector_store, open(VECTOR_META, "w"), indent=2)


def store_vector(topic, content):
    with lock:
        emb = embed(content)
        index.add(emb)

        vector_store.append({
            "topic": topic,
            "content": content,
            "timestamp": time.time(),
            "access": 0
        })

        persist_vector()


def retrieve_vector(query, k=TOP_K):

    if len(vector_store) == 0:
        return []

    emb = embed(query)
    _, ids = index.search(emb, k)

    results = []
    for i in ids[0]:
        if i < len(vector_store):
            vector_store[i]["access"] += 1
            results.append(vector_store[i]["content"])

    persist_vector()
    return results


# ============================================================
# WORKING MEMORY (AGENT THINKING BUFFER)
# ============================================================
working_memory = []


def update_working_memory(item):
    working_memory.append({
        "content": item,
        "time": time.time()
    })

    if len(working_memory) > WORKING_MEMORY_LIMIT:
        working_memory.pop(0)


def get_working_memory():
    return [w["content"] for w in working_memory]


# ============================================================
# EPISODIC MEMORY (EXPERIMENT HISTORY)
# ============================================================
episodic_memory = json.load(open(EPISODIC_PATH)) if os.path.exists(EPISODIC_PATH) else []


def store_episode(topic, plan, evaluation):
    episodic_memory.append({
        "topic": topic,
        "plan": plan,
        "evaluation": evaluation,
        "timestamp": time.time()
    })

    json.dump(episodic_memory, open(EPISODIC_PATH, "w"), indent=2)


def retrieve_episodes(topic):
    return [
        e for e in episodic_memory
        if topic.lower() in e["topic"].lower()
    ]


# ============================================================
# SEMANTIC MEMORY (KNOWLEDGE ABSTRACTION)
# ============================================================
semantic_memory = json.load(open(SEMANTIC_PATH)) if os.path.exists(SEMANTIC_PATH) else []


def update_semantic_memory(topic, summary):
    semantic_memory.append({
        "topic": topic,
        "knowledge": summary,
        "time": time.time()
    })

    json.dump(semantic_memory, open(SEMANTIC_PATH, "w"), indent=2)


def retrieve_semantic(topic):
    return [
        s["knowledge"]
        for s in semantic_memory
        if topic.lower() in s["topic"].lower()
    ]


# ============================================================
# CURIOSITY MODULE (AUTO RESEARCH DISCOVERY)
# ============================================================
def curiosity_engine(topic):
    """
    Generates exploratory research directions
    based on past semantic knowledge.
    """

    related = retrieve_semantic(topic)

    suggestions = []

    for r in related:
        suggestions.append(
            f"Explore extension of: {r[:120]}"
        )

    if not suggestions:
        suggestions.append(
            f"Investigate unexplored variations of {topic}"
        )

    return suggestions


# ============================================================
# MASTER MEMORY INTERFACE
# ============================================================
def store_research_cycle(topic, report, plan, evaluation):
    """
    Called by coordinator after pipeline completion.
    """

    store_vector(topic, report)
    store_episode(topic, plan, evaluation)
    update_semantic_memory(topic, report[:500])

    logger.info("Research cycle stored across cognitive memory.")


def retrieve_context(topic):
    """
    Unified memory retrieval for agents.
    """

    vectors = retrieve_vector(topic)
    semantic = retrieve_semantic(topic)
    working = get_working_memory()

    return "\n\n".join(
        working + semantic + vectors
    )