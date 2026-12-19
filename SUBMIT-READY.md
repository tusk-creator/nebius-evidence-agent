# SUBMIT-READY — Nebius Evidence Agent (draft, NOT submitted)

Status: build ready in mock mode 19 Dec 2026. Devpost submit is NOT now —
deadline Fri 12 Mar 2027 03:00 WIB. Registration-form eligibility check,
Builder Program credits, live captures, and demo video are still pending
(parent agent handles registration/credits via browser).

## Devpost fields (draft)

- Name: Nebius Evidence Agent
- Tagline: An agent that proves itself — every answer ships with its evidence pack and failure log.
- Built With: python, nebius-token-factory, nvidia-nemotron, tavily
- Repo: https://github.com/tusk-creator/nebius-evidence-agent
- Try it out: repo + `python3 main.py demo` (no keys needed); live mode with
  NEBIUS_API_KEY + TAVILY_API_KEY.

## Story (draft)

Most research agents show an answer and some citations. Citations are
displayed but rarely verified claim-by-claim, so a fluent answer can cite a
real source for a fact the source never said.

Nebius Evidence Agent is a four-agent pipeline — planner, researcher,
composer, verifier — running directly on Nebius Token Factory with NVIDIA
Nemotron 3.5 Super VL and Tavily grounding at runtime. The verifier checks
every claim against quoted source passages; unsupported claims are dropped
from the answer and published in a failure log. If nothing is supported,
the agent abstains. Every answer ships as an evidence pack (JSON, Markdown,
HTML) with a SHA-256, and an open harness scores the pipeline on a fixed
question set, failures included.

Measured in mock mode: 27/27 extreme unit tests, cold start 94.5 ms,
citation accuracy 1.0, abstention accuracy 1.0 on the fixed set, with
planted hallucinations dropped and logged. AI disclosure: built with AI
coding assistance under human direction.

## Checklist

- [x] Preflight build LULUS
- [x] evaluate.py 27/27 + benchmark log
- [x] Repo public + Apache-2.0 detected
- [ ] Devpost registration + eligibility checkbox check (ConstructEd lesson)
- [ ] Builder Program credits ($25 Token Factory + $25 AI Cloud + $25 Tavily)
- [ ] Live Token Factory run captured (Nemotron 3.5 Super VL)
- [ ] Live Tavily run captured; fixtures replaced with live captures
- [ ] Demo video <3 min, public YouTube, audio explains Nebius use
- [ ] Preflight submit re-run before actual Devpost submit
