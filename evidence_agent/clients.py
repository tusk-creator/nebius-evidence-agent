"""API clients: Nebius Token Factory (direct), Tavily, and recorded mocks.

Live mode talks straight to the Nebius Token Factory inference API
(OpenAI-compatible) — no third-party router, per the hackathon rules.
Keys come from environment variables only; nothing is hardcoded.
Mock mode replays recorded fixtures so the whole pipeline and the test
suite run with zero API keys and zero cost.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

TOKEN_FACTORY_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
DEFAULT_MODEL = "nvidia/Nemotron-3.5-Super-VL"
TAVILY_SEARCH_URL = "https://api.tavily.com/search"


class ApiError(RuntimeError):
    """Any transport, HTTP, timeout, or malformed-response failure."""


def _post_json(url: str, payload: dict, headers: dict, timeout: float, opener) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    for key, value in headers.items():
        req.add_header(key, value)
    try:
        with opener(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:  # pragma: no cover - exercised via fake opener
        raise ApiError(f"HTTP {exc.code} from {url}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ApiError(f"request to {url} failed: {exc}") from exc
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ApiError(f"malformed JSON from {url}") from exc
    if not isinstance(parsed, dict):
        raise ApiError(f"unexpected response shape from {url}: {type(parsed).__name__}")
    return parsed


class TokenFactoryClient:
    """Direct client for Nebius Token Factory chat completions."""

    def __init__(self, api_key=None, base_url=None, model=None, timeout=60.0, opener=None):
        self.api_key = api_key if api_key is not None else os.environ.get("NEBIUS_API_KEY", "")
        self.base_url = (base_url or os.environ.get("NEBIUS_BASE_URL") or TOKEN_FACTORY_BASE_URL).rstrip("/")
        self.model = model or os.environ.get("NEBIUS_MODEL") or DEFAULT_MODEL
        self.timeout = timeout
        self._opener = opener or urllib.request.urlopen
        self.calls = 0

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def chat(self, messages, temperature=0.2, max_tokens=1200) -> str:
        if not self.configured:
            raise ApiError("NEBIUS_API_KEY is not set")
        if not messages:
            raise ApiError("chat called with no messages")
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        body = _post_json(f"{self.base_url}/chat/completions", payload, headers, self.timeout, self._opener)
        self.calls += 1
        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ApiError("malformed chat completion response: missing choices[0].message.content") from exc
        if not isinstance(content, str) or not content.strip():
            raise ApiError("malformed chat completion response: empty content")
        return content


class TavilyClient:
    """Tavily search grounding client."""

    def __init__(self, api_key=None, timeout=30.0, opener=None):
        self.api_key = api_key if api_key is not None else os.environ.get("TAVILY_API_KEY", "")
        self.timeout = timeout
        self._opener = opener or urllib.request.urlopen
        self.calls = 0

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def search(self, query: str, max_results: int = 5) -> list:
        if not self.configured:
            raise ApiError("TAVILY_API_KEY is not set")
        if not query or not query.strip():
            return []
        payload = {
            "api_key": self.api_key,
            "query": query[:400],
            "max_results": max(1, min(int(max_results), 10)),
            "search_depth": "basic",
            "include_answer": False,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        body = _post_json(TAVILY_SEARCH_URL, payload, headers, self.timeout, self._opener)
        self.calls += 1
        results = body.get("results")
        if not isinstance(results, list):
            raise ApiError("malformed Tavily response: missing results list")
        sources = []
        for item in results:
            if not isinstance(item, dict):
                continue
            sources.append({
                "title": str(item.get("title") or ""),
                "url": str(item.get("url") or ""),
                "content": str(item.get("content") or ""),
            })
        return sources


class MockModelClient:
    """Recorded-fixture model. Routes by the ROLE marker in the system prompt."""

    model = "mock-recorded-fixture"

    def __init__(self, scenario: dict):
        self.scenario = scenario or {}
        self.calls = 0

    @property
    def configured(self) -> bool:
        return True

    def chat(self, messages, temperature=0.2, max_tokens=1200) -> str:
        self.calls += 1
        system = ""
        for msg in messages:
            if isinstance(msg, dict) and msg.get("role") == "system":
                system = str(msg.get("content") or "")
                break
        if "ROLE: planner" in system:
            return json.dumps({"subqueries": self.scenario.get("subqueries") or []})
        if "ROLE: composer" in system:
            draft = self.scenario.get("draft")
            if not draft:
                raise ApiError("mock fixture has no recorded draft")
            return str(draft)
        raise ApiError(f"mock fixture has no recorded response for system prompt: {system[:80]!r}")


class MockSearchClient:
    """Recorded-fixture search: returns the scenario's recorded sources."""

    def __init__(self, scenario: dict):
        self.scenario = scenario or {}
        self.calls = 0

    @property
    def configured(self) -> bool:
        return True

    def search(self, query: str, max_results: int = 5) -> list:
        self.calls += 1
        if not query or not query.strip():
            return []
        sources = self.scenario.get("sources") or []
        return [dict(s) for s in sources[: max(1, int(max_results))]]
