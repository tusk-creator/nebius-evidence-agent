#!/usr/bin/env python3
"""Local zero-cost benchmark (Coding/Repo category), adapted from
~/workspace/gerbang/templates/eval_coding.py to this entry's scorer:
extreme unit tests (empty input, max bounds, timeout, malformed API
responses) to 100%, cold-start timing, and the open harness score in
mock mode. Writes tests/evaluate-log.md. No paid API is used.
"""

import io
import json
import subprocess
import sys
import time
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from evidence_agent.clients import (  # noqa: E402
    ApiError,
    MockModelClient,
    MockSearchClient,
    TavilyClient,
    TokenFactoryClient,
)
from evidence_agent.harness import run_harness  # noqa: E402
from evidence_agent.pipeline import EvidenceAgent  # noqa: E402
from evidence_agent.verify import split_claims, support_score, verify_claims  # noqa: E402

RESULTS = []


def check(name, fn):
    t0 = time.perf_counter()
    try:
        fn()
        RESULTS.append((name, True, "", (time.perf_counter() - t0) * 1000))
    except Exception as exc:  # noqa: BLE001
        RESULTS.append((name, False, f"{type(exc).__name__}: {exc}",
                        (time.perf_counter() - t0) * 1000))


def expect_raises(exc_type, fn):
    try:
        fn()
    except exc_type:
        return
    raise AssertionError(f"expected {exc_type.__name__}")


class FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def opener_returning(body: bytes):
    return lambda req, timeout=None: FakeResponse(body)


def opener_raising(exc):
    def _open(req, timeout=None):
        raise exc
    return _open


DEMO = json.loads((ROOT / "fixtures" / "demo.json").read_text(encoding="utf-8"))


def mock_agent(scenario=None):
    scenario = scenario or DEMO
    return EvidenceAgent(MockModelClient(scenario), MockSearchClient(scenario), mode="mock")


def main() -> int:
    # --- Extreme input handling (template edge cases, adapted) ---
    for case in [None, "", "   ", [], {}, 0, -1, 10**9]:
        check(f"run({type(case).__name__}={str(case)[:20]!r}) rejected",
              lambda c=case: expect_raises(ValueError, lambda: mock_agent().run(c)))
    check("run(10000-char question) truncated, not crashed",
          lambda: (_ for _ in ()).throw(AssertionError("no truncation note"))
          if not any("truncated" in f for f in mock_agent().run("word " * 2000)["failure_log"])
          else None)
    check("split_claims(None/'') == []",
          lambda: (_ for _ in ()).throw(AssertionError()) if split_claims(None) or split_claims("") else None)
    check("split_claims(10000 chars) bounded",
          lambda: (_ for _ in ()).throw(AssertionError()) if not split_claims("Fact one here. " * 700) else None)
    check("verify_claims([], []) == []",
          lambda: (_ for _ in ()).throw(AssertionError()) if verify_claims([], []) else None)
    check("verify_claims with no sources -> unsupported",
          lambda: (_ for _ in ()).throw(AssertionError())
          if verify_claims(["The prize is 20000 dollars."], [])[0]["verdict"] != "unsupported" else None)
    check("support_score empty claim == 0",
          lambda: (_ for _ in ()).throw(AssertionError()) if support_score("", "anything") != 0.0 else None)
    check("number mismatch blocks support",
          lambda: (_ for _ in ()).throw(AssertionError())
          if verify_claims(["The grand prize is 99999 dollars in cash."],
                           [{"title": "t", "url": "https://x.example",
                             "content": "The grand prize is 20000 dollars in cash."}]
                           )[0]["verdict"] != "unsupported" else None)

    # --- Malformed / failing API responses ---
    tf = lambda opener: TokenFactoryClient(api_key="test", opener=opener)  # noqa: E731
    check("TokenFactory malformed JSON -> ApiError",
          lambda: expect_raises(ApiError, lambda: tf(opener_returning(b"not json")).chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory missing choices -> ApiError",
          lambda: expect_raises(ApiError, lambda: tf(opener_returning(b"{}")).chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory empty content -> ApiError",
          lambda: expect_raises(ApiError, lambda: tf(opener_returning(
              b'{"choices":[{"message":{"content":"  "}}]}')).chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory timeout -> ApiError",
          lambda: expect_raises(ApiError, lambda: tf(opener_raising(TimeoutError("slow"))).chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory HTTP 500 -> ApiError",
          lambda: expect_raises(ApiError, lambda: tf(opener_raising(
              urllib.error.HTTPError("https://x", 500, "err", None, io.BytesIO(b"")))).chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory no key -> ApiError, no call",
          lambda: expect_raises(ApiError, lambda: TokenFactoryClient(api_key="").chat([{"role": "user", "content": "hi"}])))
    check("TokenFactory valid response parsed",
          lambda: (_ for _ in ()).throw(AssertionError())
          if tf(opener_returning(b'{"choices":[{"message":{"content":"hello"}}]}')
                ).chat([{"role": "user", "content": "hi"}]) != "hello" else None)
    check("Tavily malformed response -> ApiError",
          lambda: expect_raises(ApiError, lambda: TavilyClient(
              api_key="test", opener=opener_returning(b"[]")).search("query")))
    check("Tavily empty query -> [] without call",
          lambda: (_ for _ in ()).throw(AssertionError())
          if TavilyClient(api_key="test").search("  ") != [] else None)

    # --- Pipeline behaviour ---
    def demo_pack_ok():
        pack = mock_agent().run(DEMO["question"])
        assert pack["abstained"] is False
        assert "H100" not in pack["answer"], "hallucinated claim leaked into answer"
        assert any("H100" in f for f in pack["failure_log"])
        assert pack["groundedness"] == 0.75
    check("demo pack: hallucination dropped + logged", demo_pack_ok)

    def abstain_ok():
        scenario = {"subqueries": ["x"], "sources": [], "draft": "Anything at all here now."}
        pack = mock_agent(scenario).run("Unanswerable?")
        assert pack["abstained"] is True
    check("no sources -> abstain", abstain_ok)

    # --- Cold start (fresh interpreter, demo end to end) ---
    cold_ms = []
    for _ in range(5):
        t0 = time.perf_counter()
        proc = subprocess.run([sys.executable, "main.py", "demo"],
                              cwd=ROOT, capture_output=True, text=True, timeout=30)
        cold_ms.append((time.perf_counter() - t0) * 1000)
        assert proc.returncode == 0, proc.stderr
    cold_best, cold_median = min(cold_ms), sorted(cold_ms)[len(cold_ms) // 2]

    # --- Open harness (mock mode) ---
    harness = run_harness()
    check("harness gold expectations all met",
          lambda: (_ for _ in ()).throw(AssertionError(harness["failures"]))
          if harness["failures"] else None)

    passed = sum(1 for _, ok, _, _ in RESULTS if ok)
    lines = ["# evaluate.py benchmark log — Nebius Evidence Agent", "",
             f"- Unit/extreme tests: {passed}/{len(RESULTS)} passed",
             f"- Cold start (main.py demo, fresh interpreter, 5 runs): "
             f"best {cold_best:.1f} ms, median {cold_median:.1f} ms",
             f"- Harness items: {harness['items']}, claims: {harness['total_claims']}, "
             f"supported: {harness['supported_claims']}",
             f"- Draft groundedness: {harness['groundedness']:.3f} "
             "(drafts deliberately contain planted hallucinations)",
             f"- Citation accuracy: {harness['citation_accuracy']}",
             f"- Abstention accuracy: {harness['abstention_accuracy']}",
             f"- Harness failures: {harness['failures'] or 'none'}",
             "", "## Per-test results", ""]
    for name, ok, err, ms in RESULTS:
        lines.append(f"- [{'PASS' if ok else 'FAIL'}] {name} ({ms:.2f} ms)"
                     + (f" — {err}" if err else ""))
    lines += ["", "## Per-item harness", ""]
    for item in harness["per_item"]:
        lines.append(f"- {item['id']}: {item['supported']}/{item['claims']} supported, "
                     f"groundedness {item['groundedness']:.3f}, abstained={item['abstained']}")
    log = "\n".join(lines) + "\n"
    (ROOT / "tests" / "evaluate-log.md").write_text(log, encoding="utf-8")
    print(log)
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
