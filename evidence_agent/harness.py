"""Open evaluation harness: fixed question set, published scores + failures.

Each eval item carries recorded sources and a recorded draft (mock mode),
plus gold expectations. The harness measures groundedness (supported /
total claims), citation accuracy (supported claims whose best source is
the gold domain), and abstention correctness on unanswerable questions.
Failures are listed, never averaged away.
"""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

from .clients import MockModelClient, MockSearchClient
from .pipeline import EvidenceAgent

DEFAULT_EVAL_PATH = Path(__file__).resolve().parent.parent / "eval" / "questions.json"


def load_questions(path=None) -> list:
    data = json.loads(Path(path or DEFAULT_EVAL_PATH).read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("eval set must be a non-empty JSON list")
    return data


def run_harness(questions=None) -> dict:
    items = questions if questions is not None else load_questions()
    per_item, failures = [], []
    total_claims = total_supported = citation_hits = citation_total = 0
    abstain_correct = abstain_total = 0
    for item in items:
        agent = EvidenceAgent(MockModelClient(item), MockSearchClient(item), mode="mock")
        pack = agent.run(item["question"])
        gold = item.get("gold") or {}
        supported = [v for v in pack["claims"] if v["verdict"] == "supported"]
        total_claims += len(pack["claims"])
        total_supported += len(supported)
        for needle in gold.get("supported_contains") or []:
            if not any(needle.lower() in v["claim"].lower() for v in supported):
                failures.append(f"{item['id']}: expected supported claim containing {needle!r}")
        for needle in gold.get("unsupported_contains") or []:
            if any(needle.lower() in v["claim"].lower() for v in supported):
                failures.append(f"{item['id']}: claim containing {needle!r} wrongly supported")
        gold_domain = gold.get("citation_domain")
        if gold_domain:
            for v in supported:
                citation_total += 1
                if urlparse(v["source_url"]).netloc.endswith(gold_domain):
                    citation_hits += 1
                else:
                    failures.append(
                        f"{item['id']}: citation domain {urlparse(v['source_url']).netloc} "
                        f"!= gold {gold_domain}"
                    )
        if "expect_abstain" in gold:
            abstain_total += 1
            if pack["abstained"] == bool(gold["expect_abstain"]):
                abstain_correct += 1
            else:
                failures.append(
                    f"{item['id']}: abstained={pack['abstained']} "
                    f"but gold expect_abstain={gold['expect_abstain']}"
                )
        per_item.append({
            "id": item["id"],
            "claims": len(pack["claims"]),
            "supported": len(supported),
            "groundedness": pack["groundedness"],
            "abstained": pack["abstained"],
        })
    return {
        "items": len(items),
        "total_claims": total_claims,
        "supported_claims": total_supported,
        "groundedness": round(total_supported / total_claims, 3) if total_claims else 0.0,
        "citation_accuracy": round(citation_hits / citation_total, 3) if citation_total else None,
        "abstention_accuracy": round(abstain_correct / abstain_total, 3) if abstain_total else None,
        "per_item": per_item,
        "failures": failures,
    }
