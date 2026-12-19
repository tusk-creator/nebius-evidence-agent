# Nebius Evidence Agent — an agent that proves itself

Most research agents show you an answer and some citations. This one shows
you the audit: every claim in its answer is checked against a quoted source
passage, unsupported claims are dropped **and published in a failure log**,
and an open evaluation harness scores the whole pipeline on a fixed
question set — including the failures.

Built for the Nebius AI Builder Hackathon. Inference runs **directly on
Nebius Token Factory** (OpenAI-compatible API, no third-party router) with
**NVIDIA Nemotron 3.5 Super VL**; web grounding uses **Tavily** at runtime.

## The problem

Agent demos cherry-pick successes. Citations are displayed but rarely
verified claim-by-claim, so a fluent answer can cite a real source for a
fact the source never said. Judges, reviewers, and users cannot tell the
difference without re-doing the research themselves.

## How it works

Four agents, one evidence pack:

1. **Planner** (Nemotron 3.5 Super VL on Token Factory) turns the question
   into 1–4 search subqueries.
2. **Researcher** (Tavily) retrieves sources for each subquery.
3. **Composer** (Nemotron 3.5 Super VL on Token Factory) drafts an answer
   from the sources only, one claim per sentence.
4. **Verifier** (deterministic, auditable) checks every claim against every
   source: a claim is *supported* only when a quoted passage covers its
   content words **and** every number in the claim appears in that source.

The final answer contains **only supported claims**. Unsupported claims are
listed in the pack's failure log with their support score. If nothing is
supported, the agent abstains and says so. Each pack (JSON + Markdown +
HTML) carries a SHA-256 over question/answer/verdicts, so a pack can be
filed, shared, and re-checked offline forever.

## Run it

Zero dependencies — Python 3.10+ standard library only.

```bash
# Recorded-fixture demo, no API keys needed
python3 main.py demo

# Open evaluation harness (mock mode, published scores + failures)
python3 main.py eval

# Local benchmark: extreme unit tests + cold start + harness
python3 evaluate.py

# Live mode (direct Token Factory + Tavily)
export NEBIUS_API_KEY=...   # from tokenfactory.nebius.com
export TAVILY_API_KEY=...
python3 main.py ask "What does the Nebius Builder Program give new members?" --out pack/
```

Live defaults: base URL `https://api.tokenfactory.nebius.com/v1`, model
`nvidia/Nemotron-3.5-Super-VL` (override with `NEBIUS_BASE_URL` /
`NEBIUS_MODEL`). Keys are read from the environment only, never hardcoded.
Without keys the CLI falls back to recorded fixtures and prints that it did.

## Measured results (mock mode, 19 Dec 2026)

From `evaluate.py` — full log in `tests/evaluate-log.md`, harness detail in
`eval/RESULTS.md`:

- Extreme unit tests: **27/27 passed** (empty/None/huge inputs, timeout,
  HTTP 500, malformed JSON, missing choices, number-mismatch blocking).
- Cold start (`main.py demo`, fresh interpreter): **best 94.5 ms**.
- Open harness: 8 fixed questions, 22 claims. Drafts deliberately contain
  planted hallucinations; draft groundedness **0.545**, and **every**
  unsupported claim was dropped from the final answer and logged.
- Citation accuracy **1.0**, abstention accuracy **1.0** (both unanswerable
  questions correctly abstained).

Honest limits: fixtures are hand-authored in recorded-response format from
public Nebius/Devpost facts, because Builder Program credits had not landed
yet when this was built; they will be replaced with live captures. The
verifier is lexical, not semantic — it can miss paraphrase support (that
shows up as a published unsupported verdict, which is the safe direction)
and it is not a truth oracle for the sources themselves.

## Layout

- `main.py` — CLI (`demo` / `ask` / `eval`)
- `evidence_agent/clients.py` — Token Factory + Tavily clients, recorded mocks
- `evidence_agent/pipeline.py` — planner → researcher → composer → verifier
- `evidence_agent/verify.py` — claim splitting + deterministic verification
- `evidence_agent/pack.py` — evidence pack rendering (Markdown/HTML)
- `evidence_agent/harness.py` — open evaluation harness
- `eval/questions.json` — fixed eval set with gold expectations
- `fixtures/demo.json` — recorded demo scenario
- `evaluate.py` — local benchmark, writes `tests/evaluate-log.md`

## AI disclosure

This project was built with AI coding assistance (Muse) under human
direction; the shipped product itself is the multi-agent pipeline above.
All entry text is original. License: Apache-2.0.
