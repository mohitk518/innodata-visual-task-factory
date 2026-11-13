# Benchmark results

## Data validation (executed 2026-11-13)
Command: `python -m isofactory generate --out samples/v0 --n 40 --seed 1000`
Full report: `samples/v0/validation_report.json`

| Metric | Result |
|---|---|
| Diagrams | 40 (+33 twin images) |
| Tasks | 226 |
| Ground truth vs independent pixel verifier | **226 / 226 agree (100%)** |
| By family | reach 40/40 · component 40/40 · whatif 40/40 · isolate 40/40 · reach_pair 66/66 |
| Wall time | 90 s (OCR dominates) |

Separate stress run (`seeds 0–119`, all-pairs checks of reachability, components and isolation sets):
1 mismatch found on seed 92 — two valve tags placed close enough to OCR as one word. Fixed by enforcing ≥ 8 px tag
spacing (also a legibility fix for models/humans). Re-run after fix: see above.

Unit tests: `pytest` — 10 passed.

## Known imbalance
`reach` answers 32 yes / 8 no; `whatif` 29 yes / 11 no. Plants are usually highly connected. Fix planned
(rebalance by rejection sampling); `reach_pair` is balanced by construction (33/33).

## Model evaluation
**Not run yet.** Waiting for organiser-provided model API access / target model list. No model results exist.
