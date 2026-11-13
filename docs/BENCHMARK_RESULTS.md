# Benchmark results

All numbers below were produced by commands in this repo. **No frontier-model results exist yet** (see Blockers).

## Data validation — samples/v1 (executed 2026-11-14)
Command: `python -m isofactory generate --out samples/v1 --n 100 --seed 1000` (314 s)
Report: `samples/v1/validation_report.json`

| Metric | Result |
|---|---|
| Diagrams (base + twin images) | 100 base, 232 images total |
| Tasks | 740 |
| Ground truth vs independent pixel verifier (question text + pixels only) | **740 / 740 agree** |
| By family | flow 98/98 · reach_set 100/100 · whatif 100/100 · isolated 78/78 · isolate_set 100/100 · pair_state 178/178 · pair_check 86/86 |

Answer balance (yes/no families): flow 49/49 · whatif 50/50 · isolated 38 yes / 40 no · pair_state 89/89 · pair_check 43/43.
Set families: reach_set 29 empty / 71 non-empty · isolate_set 34 empty / 66 non-empty (target ≈30% empty).

## Verifier stress history
| Date | Run | Result | Action |
|---|---|---|---|
| 11-13 | v0, seeds 0–119 all-pairs | 1 mismatch (two valve tags OCR'd as one word) | ≥8 px tag spacing |
| 11-14 | v1, 15 plants | 2 mismatches: long tags touched narrow tank outlines → OCR dropped "T" | auto-fit tag font inside shapes; small tanks drawn as rounded squares |
| 11-14 | v1, 60 plants | 386/386 | — |
| 11-14 | v1, samples/v1 100 plants | 740/740 | — |
| 11-14 | Determinism bug found by tests: edge order depended on PYTHONHASHSEED | fixed (sorted), regression test added | — |

Unit + mutation tests: `pytest` — 26 passed (incl. pixel mutations: erase pipe, paint valve closed, join crossing).

## Baselines on samples/v1 (deterministic, no model calls)
See `results/v1/BASELINES.md` for full tables.

| Baseline | Correct | Notes |
|---|---|---|
| always-yes | 332/740 | 0.50 on every yes/no family → balance confirmed; minimal-pair accuracy 0.0 |
| always-no | 334/740 | as above |
| random | 326/740 | pair accuracy ≈ 0.25 as expected |
| pixel-verifier | 740/740 | ceiling / sanity check (pair accuracy 1.0) |

## Model evaluation
**Blocked.** No `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` or `GEMINI_API_KEY` in this workspace; organiser model access
not yet received. `python -m isofactory evaluate --model anthropic:<model>` exits with
`BLOCKED: ... No results were produced.` Nothing has been estimated or simulated.
