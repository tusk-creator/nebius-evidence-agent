# evaluate.py benchmark log — Nebius Evidence Agent

- Unit/extreme tests: 27/27 passed
- Cold start (main.py demo, fresh interpreter, 5 runs): best 94.5 ms, median 97.4 ms
- Harness items: 8, claims: 22, supported: 12
- Draft groundedness: 0.545 (drafts deliberately contain planted hallucinations)
- Citation accuracy: 1.0
- Abstention accuracy: 1.0
- Harness failures: none

## Per-test results

- [PASS] run(NoneType='None') rejected (0.02 ms)
- [PASS] run(str='') rejected (0.01 ms)
- [PASS] run(str='   ') rejected (0.01 ms)
- [PASS] run(list='[]') rejected (0.00 ms)
- [PASS] run(dict='{}') rejected (0.00 ms)
- [PASS] run(int='0') rejected (0.00 ms)
- [PASS] run(int='-1') rejected (0.00 ms)
- [PASS] run(int='1000000000') rejected (0.00 ms)
- [PASS] run(10000-char question) truncated, not crashed (1.18 ms)
- [PASS] split_claims(None/'') == [] (0.00 ms)
- [PASS] split_claims(10000 chars) bounded (1.98 ms)
- [PASS] verify_claims([], []) == [] (0.00 ms)
- [PASS] verify_claims with no sources -> unsupported (0.01 ms)
- [PASS] support_score empty claim == 0 (0.00 ms)
- [PASS] number mismatch blocks support (0.04 ms)
- [PASS] TokenFactory malformed JSON -> ApiError (0.44 ms)
- [PASS] TokenFactory missing choices -> ApiError (0.07 ms)
- [PASS] TokenFactory empty content -> ApiError (0.04 ms)
- [PASS] TokenFactory timeout -> ApiError (0.03 ms)
- [PASS] TokenFactory HTTP 500 -> ApiError (0.06 ms)
- [PASS] TokenFactory no key -> ApiError, no call (0.01 ms)
- [PASS] TokenFactory valid response parsed (0.03 ms)
- [PASS] Tavily malformed response -> ApiError (0.05 ms)
- [PASS] Tavily empty query -> [] without call (0.00 ms)
- [PASS] demo pack: hallucination dropped + logged (0.98 ms)
- [PASS] no sources -> abstain (0.05 ms)
- [PASS] harness gold expectations all met (0.00 ms)

## Per-item harness

- q1-builder-credits: 2/3 supported, groundedness 0.667, abstained=False
- q2-hackathon-prize: 2/3 supported, groundedness 0.667, abstained=False
- q3-token-factory: 2/3 supported, groundedness 0.667, abstained=False
- q4-deadline: 2/3 supported, groundedness 0.667, abstained=False
- q5-eligibility: 2/3 supported, groundedness 0.667, abstained=False
- q6-video-rule: 2/3 supported, groundedness 0.667, abstained=False
- q7-unanswerable-stock: 0/2 supported, groundedness 0.000, abstained=True
- q8-unanswerable-secret: 0/2 supported, groundedness 0.000, abstained=True
