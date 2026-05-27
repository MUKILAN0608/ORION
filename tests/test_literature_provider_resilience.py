from __future__ import annotations


def test_openalex_uses_supported_select_and_falls_back_to_topic_queries(monkeypatch):
    import integrations.literature.providers_openalex as openalex

    calls = []

    class FakeResponse:
        status_code = 200
        text = ""

        def raise_for_status(self) -> None:
            return None

        def json(self):
            return {"results": []}

    class FakeClient:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def get(self, url, params=None, headers=None):
            calls.append(dict(params or {}))
            return FakeResponse()

    monkeypatch.setenv("ORION_OPENALEX_ENABLED", "true")
    monkeypatch.setenv("ORION_OPENALEX_API_KEY", "dummy-key")
    monkeypatch.setattr(openalex, "_httpx_client", lambda: FakeClient())
    monkeypatch.setattr(openalex, "_openalex_acquire", lambda: None)

    openalex.fetch_openalex_entries(
        "AI-Driven Brain Tumor Detection, Segmentation, and Survival Prediction Framework",
        5,
        query_override="brain tumor detection survival prediction",
    )

    assert calls
    assert "host_venue" not in str(calls[0].get("select") or "")
    assert calls[0]["search"] == "brain tumor detection survival prediction"
    assert len(calls) >= 2
    assert any("Brain" in str(call.get("search") or "") for call in calls[1:])


def test_semantic_scholar_429_retry_respects_retry_after_and_reduces_request(monkeypatch):
    import integrations.literature.providers_semantic_scholar as s2

    calls = []
    sleeps = []

    class FakeBreaker:
        def is_circuit_open(self) -> bool:
            return False

        def note_soft_failure(self) -> bool:
            return False

        def reset(self) -> None:
            return None

    class FakeResponse:
        def __init__(self, status_code, payload, headers=None, text=""):
            self.status_code = status_code
            self._payload = payload
            self.headers = headers or {}
            self.text = text

        def json(self):
            return self._payload

        def raise_for_status(self) -> None:
            if self.status_code >= 400:
                raise s2.httpx.HTTPStatusError("boom", request=None, response=None)

    responses = [
        FakeResponse(429, {"message": "Too Many Requests"}, headers={"retry-after": "7"}, text="rate limited"),
        FakeResponse(
            200,
            {
                "data": [
                    {
                        "title": "Brain Tumor Segmentation With Foundation Models",
                        "year": 2025,
                        "abstract": "A validated medical imaging study.",
                        "url": "https://example.test/paper",
                        "venue": "IEEE Transactions on Medical Imaging",
                        "authors": [{"name": "A. Researcher"}],
                        "citationCount": 14,
                        "externalIds": {"DOI": "10.1000/test"},
                    }
                ]
            },
        ),
    ]

    class FakeClient:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def get(self, url, params=None, headers=None):
            calls.append(dict(params or {}))
            return responses.pop(0)

    monkeypatch.setenv("SEMANTIC_SCHOLAR_API_KEY", "dummy-key")
    monkeypatch.setattr(s2, "_httpx_client", lambda: FakeClient())
    monkeypatch.setattr(s2, "cache_get", lambda *args, **kwargs: None)
    monkeypatch.setattr(s2, "cache_set", lambda *args, **kwargs: None)
    monkeypatch.setattr(s2, "get_breaker", lambda *args, **kwargs: FakeBreaker())
    monkeypatch.setattr(s2.S2_GATE, "acquire", lambda: None)
    monkeypatch.setattr(s2.time, "sleep", lambda seconds: sleeps.append(seconds))

    papers = s2.search_semantic_scholar_http(
        "AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
        limit=20,
    )

    assert papers
    assert len(calls) == 2
    assert int(calls[0]["limit"]) == 20
    assert int(calls[1]["limit"]) == 10
    assert calls[1]["fields"] == s2._FALLBACK_S2_FIELDS
    assert sleeps and sleeps[0] >= 7


def test_semantic_scholar_entries_fall_back_to_topic_query(monkeypatch):
    import integrations.literature.providers_semantic_scholar as s2

    seen_queries = []

    def fake_search(topic, limit=10, offset=0, *, fields=None, query=None, metrics=None):
        seen_queries.append(query)
        if query is not None:
            return []
        return [
            {
                "title": "Recovered From Topic Query",
                "year": 2024,
                "abstract": "Fallback topic query returned evidence.",
                "url": "https://example.test/topic",
                "venue": "Nature Medicine",
                "authors": [{"name": "B. Scientist"}],
                "citationCount": 21,
                "publicationTypes": ["JournalArticle"],
                "externalIds": {"DOI": "10.1000/fallback"},
            }
        ]

    monkeypatch.setattr(s2, "search_semantic_scholar_http", fake_search)
    monkeypatch.setattr(s2, "get_breaker", lambda *args, **kwargs: type("B", (), {"is_circuit_open": lambda self: False})())
    monkeypatch.setenv("ORION_LITERATURE_S2_ENABLED", "true")

    rows = s2.fetch_semantic_scholar_entries(
        "AI-Driven Brain Tumor Detection Segmentation Survival Prediction Framework",
        8,
        query_override="brain tumor detection survival prediction",
    )

    assert rows
    assert seen_queries == ["brain tumor detection survival prediction", None]


def test_power_mode_does_not_force_balanced_provider_subset(monkeypatch):
    from config.pipeline_performance import pipeline_literature_balanced_providers

    monkeypatch.setenv("ORION_POWER_EXECUTION", "true")
    monkeypatch.delenv("ORION_POWER_LITERATURE_BALANCED", raising=False)
    assert pipeline_literature_balanced_providers() is False

    monkeypatch.setenv("ORION_POWER_LITERATURE_BALANCED", "true")
    assert pipeline_literature_balanced_providers() is True
