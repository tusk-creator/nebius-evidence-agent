# Eval results — open harness (mock mode, 19 Dec 2026)

Fixed set: `eval/questions.json` (8 questions). Drafts deliberately contain
planted hallucinations so the verifier has something real to catch.
Reproduce: `python3 main.py eval` or `python3 evaluate.py`
(full log: `tests/evaluate-log.md`).

- Claims: 22 total, 12 supported, 10 unsupported dropped + logged
- Draft groundedness: 0.545
- Final-answer groundedness: 1.000 by construction (supported claims only)
- Citation accuracy: 1.0
- Abstention accuracy: 1.0 (q7 stock forecast, q8 private phone number)
- Gold-expectation failures: none

Per item: q1 2/3, q2 2/3, q3 2/3, q4 2/3, q5 2/3, q6 2/3,
q7 0/2 abstained, q8 0/2 abstained.

Known verifier limit, published on purpose: lexical support can mark a
true paraphrase unsupported. That failure direction is safe (abstain/drop)
but costs recall; semantic verification via a second Nemotron pass is the
planned upgrade once live credits land.
