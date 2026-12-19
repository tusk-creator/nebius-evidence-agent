"""Multi-agent pipeline: planner -> researcher -> composer -> verifier.

The verifier is deterministic (see verify.py) so every verdict in the
evidence pack can be re-checked by anyone, offline, forever. The final
answer contains ONLY supported claims; unsupported claims are published
in the failure log instead of being silently dropped or guessed.
"""

from __future__ import annotations

import hashlib
import json
import time

from .clients import ApiError
from .verify import split_claims, verify_claims

MAX_QUESTION_CHARS = 4000
MAX_SUBQUERIES = 4

PLANNER_SYSTEM = (
    "ROLE: planner. You plan web research. Reply with ONLY a JSON object "
    '{"subqueries": ["...", "..."]} with 1-4 short search queries that '
    "together cover the question. No prose."
)
COMPOSER_SYSTEM = (
    "ROLE: composer. Answer the question using ONLY the numbered sources. "
    "Write plain factual sentences, one claim per sentence. Do not cite, "
    "do not hedge, do not add facts that are not in the sources."
)


def _parse_subqueries(raw: str, fallback: str) -> list:
    try:
        parsed = json.loads(raw)
        subs = parsed.get("subqueries") if isinstance(parsed, dict) else None
        if isinstance(subs, list):
            cleaned = [str(s).strip()[:200] for s in subs if str(s).strip()]
            if cleaned:
                return cleaned[:MAX_SUBQUERIES]
    except (ValueError, TypeError):
        pass
    return [fallback]


class EvidenceAgent:
    def __init__(self, model_client, search_client, mode: str = "live"):
        self.model = model_client
        self.search = search_client
        self.mode = mode

    def run(self, question) -> dict:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")
        failures = []
        question = question.strip()
        if len(question) > MAX_QUESTION_CHARS:
            failures.append(
                f"question truncated from {len(question)} to {MAX_QUESTION_CHARS} chars"
            )
            question = question[:MAX_QUESTION_CHARS]
        trace = []
        started = time.perf_counter()

        # 1. Planner agent (Token Factory / Nemotron in live mode).
        t0 = time.perf_counter()
        try:
            raw_plan = self.model.chat([
                {"role": "system", "content": PLANNER_SYSTEM},
                {"role": "user", "content": question},
            ])
            subqueries = _parse_subqueries(raw_plan, question)
        except ApiError as exc:
            failures.append(f"planner failed, fell back to raw question: {exc}")
            subqueries = [question]
        trace.append({"step": "planner", "subqueries": subqueries,
                      "ms": round((time.perf_counter() - t0) * 1000, 1)})

        # 2. Researcher agent (Tavily grounding).
        t0 = time.perf_counter()
        sources, seen_urls = [], set()
        for sub in subqueries:
            try:
                for source in self.search.search(sub, max_results=5):
                    url = source.get("url", "")
                    if url and url not in seen_urls and source.get("content"):
                        seen_urls.add(url)
                        sources.append(source)
            except ApiError as exc:
                failures.append(f"search failed for {sub!r}: {exc}")
        trace.append({"step": "researcher", "sources_found": len(sources),
                      "ms": round((time.perf_counter() - t0) * 1000, 1)})
        if not sources:
            failures.append("no sources retrieved; agent abstains")

        # 3. Composer agent (Token Factory / Nemotron in live mode).
        t0 = time.perf_counter()
        draft = ""
        if sources:
            numbered = "\n\n".join(
                f"[{i}] {s['title']}\n{s['content'][:1200]}"
                for i, s in enumerate(sources, 1)
            )
            try:
                draft = self.model.chat([
                    {"role": "system", "content": COMPOSER_SYSTEM},
                    {"role": "user",
                     "content": f"Question: {question}\n\nSources:\n{numbered}"},
                ])
            except ApiError as exc:
                failures.append(f"composer failed: {exc}")
        trace.append({"step": "composer", "draft_chars": len(draft),
                      "ms": round((time.perf_counter() - t0) * 1000, 1)})

        # 4. Verifier agent (deterministic, auditable).
        t0 = time.perf_counter()
        claims = split_claims(draft)
        verdicts = verify_claims(claims, sources)
        supported = [v for v in verdicts if v["verdict"] == "supported"]
        unsupported = [v for v in verdicts if v["verdict"] != "supported"]
        for v in unsupported:
            failures.append(
                f"unsupported claim dropped: {v['claim']!r} "
                f"(best support {v['support_score']}, numbers_ok={v['numbers_ok']})"
            )
        trace.append({"step": "verifier", "claims": len(claims),
                      "supported": len(supported), "unsupported": len(unsupported),
                      "ms": round((time.perf_counter() - t0) * 1000, 1)})

        if supported:
            answer = " ".join(v["claim"] for v in supported)
            abstained = False
        else:
            answer = ("I cannot answer this from the retrieved sources. "
                      "See the failure log in the evidence pack.")
            abstained = True
            failures.append("abstained: zero supported claims")

        pack = {
            "question": question,
            "mode": self.mode,
            "model": getattr(self.model, "model", "unknown"),
            "answer": answer,
            "abstained": abstained,
            "draft": draft,
            "claims": verdicts,
            "sources": sources,
            "failure_log": failures,
            "trace": trace,
            "groundedness": round(len(supported) / len(claims), 3) if claims else 0.0,
            "total_ms": round((time.perf_counter() - started) * 1000, 1),
        }
        pack["pack_sha256"] = hashlib.sha256(
            json.dumps({k: pack[k] for k in ("question", "answer", "claims")},
                       sort_keys=True).encode("utf-8")
        ).hexdigest()
        return pack
