#!/usr/bin/env python3
"""Nebius Evidence Agent — an agent that proves itself.

Usage:
  python3 main.py demo                 # recorded-fixture demo, no keys needed
  python3 main.py ask "question"       # live if keys set, else recorded demo fixture
  python3 main.py ask "question" --mock
  python3 main.py eval                 # open harness, mock mode, published scores

Live mode needs NEBIUS_API_KEY (Token Factory, direct) and TAVILY_API_KEY.
Without keys the CLI falls back to recorded fixtures and says so.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from evidence_agent.clients import (  # noqa: E402
    MockModelClient,
    MockSearchClient,
    TavilyClient,
    TokenFactoryClient,
)
from evidence_agent.harness import run_harness  # noqa: E402
from evidence_agent.pack import render_html, render_markdown  # noqa: E402
from evidence_agent.pipeline import EvidenceAgent  # noqa: E402


def _load_demo() -> dict:
    return json.loads((ROOT / "fixtures" / "demo.json").read_text(encoding="utf-8"))


def build_agent(force_mock: bool = False):
    """Live when both keys exist; recorded mock otherwise. Never silent."""
    if not force_mock and os.environ.get("NEBIUS_API_KEY") and os.environ.get("TAVILY_API_KEY"):
        return EvidenceAgent(TokenFactoryClient(), TavilyClient(), mode="live")
    scenario = _load_demo()
    return EvidenceAgent(MockModelClient(scenario), MockSearchClient(scenario), mode="mock")


def _emit(pack: dict, out_dir: str | None) -> None:
    print(render_markdown(pack))
    if out_dir:
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "evidence-pack.json").write_text(
            json.dumps(pack, indent=2, ensure_ascii=False), encoding="utf-8")
        (out / "evidence-pack.md").write_text(render_markdown(pack), encoding="utf-8")
        (out / "evidence-pack.html").write_text(render_html(pack), encoding="utf-8")
        print(f"Evidence pack written to {out}/ (json, md, html)", file=sys.stderr)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="recorded-fixture demo, no API keys needed")
    ask = sub.add_parser("ask", help="ask a question (live if keys are set)")
    ask.add_argument("question")
    ask.add_argument("--mock", action="store_true", help="force recorded-fixture mode")
    ask.add_argument("--out", default=None, help="directory for evidence pack files")
    sub.add_parser("eval", help="run the open evaluation harness (mock mode)")
    args = parser.parse_args(argv)

    if args.cmd == "eval":
        result = run_harness()
        print(json.dumps(result, indent=2))
        return 0 if not result["failures"] else 1
    if args.cmd == "demo":
        scenario = _load_demo()
        agent = EvidenceAgent(MockModelClient(scenario), MockSearchClient(scenario), mode="mock")
        _emit(agent.run(scenario["question"]), None)
        return 0
    agent = build_agent(force_mock=args.mock)
    if agent.mode == "mock":
        print("NOTE: no live keys found, using recorded fixture mode.", file=sys.stderr)
    _emit(agent.run(args.question), args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
