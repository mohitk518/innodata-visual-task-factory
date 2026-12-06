# Benchmark results

All numbers below were produced by commands in this repo. The only model results are one small Gemini model (see the Real model run section below); no frontier-model results exist.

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

Unit + mutation tests: `pytest` — 57 passed, 2 skipped (incl. pixel mutations: erase pipe, paint valve closed, join crossing).

## Baselines on samples/v1 (deterministic, no model calls)
See `results/v1/BASELINES.md` for full tables.

| Baseline | Correct | Notes |
|---|---|---|
| always-yes | 332/740 | 0.50 on every yes/no family → balance confirmed; minimal-pair accuracy 0.0 |
| always-no | 334/740 | as above |
| random | 326/740 | pair accuracy ≈ 0.25 as expected |
| pixel-verifier | 740/740 | ceiling / sanity check (pair accuracy 1.0) |

## Model evaluation
Provider access in the build environment was limited to a Gemini free-tier key; `python -m isofactory evaluate --model anthropic:<model>` exits with `BLOCKED: ... No results were produced.` when a key is missing. Nothing has been estimated or simulated.

## Real model run — gemini:gemini-3.5-flash-lite (executed 2026-12-04 IST, Gemini free tier)
Command: `sh scripts/run_eval.sh gemini:gemini-3.5-flash-lite 20 10` on `results/v2/subset20` (first 20 diagrams of samples/v2 with all twins = **238 tasks**, 1 repeat).
Full report: `results/v2/REPORT_gemini_gemini-3.5-flash-lite.md`. 238/238 calls answered, 0 API errors; parse rate 1.0 (image) / 0.992 (blind).

| System | macro accuracy |
|---|---|
| gemini-3.5-flash-lite, image + prompt | **0.407** |
| same model, blind (question + legend text only, no image) | 0.472 |
| random baseline | 0.483 |
| always-yes baseline | 0.469 |

Per family (image mode, 95% Wilson CI): flow 0.55 (0.34–0.74), isolated 0.60 (0.39–0.78), whatif 0.56 (0.34–0.75), double_block 0.57 (0.33–0.79), reach_set 0.15, isolate_set 0.15, isolate_ops 0.00 (n=8), pair_* 0.45–0.50.
Minimal pairs: **"both twins correct" = 0.0 for all four pair families**; the model gave the *same* answer to both twins (image-insensitive) on 95% (pair_state), 90% (pair_check), 100% (pair_dbb), 94% (pair_legend) of pairs.
Misreading attribution (93 wrong yes/no answers): reverses_check_valves 19, ignores_flipped_legend 13, ignores_valve_state 9, ignores_check_direction 2, crossings_as_junctions 2.

Honest reading: this small model is **at chance on the benchmark** (image-mode is not above blind or random; with n=238 the differences between 0.41/0.47/0.48 are within noise). It mostly answers "no" and ignores valve state, check direction and the flipped legend. The finding supports "the tasks cannot be solved from the text, and a weak VLM does not read the diagram", but one flash-lite model **does not yet show a strengths/weaknesses profile** — a floor effect. A stronger model (and ≥2 repeats) is needed to show a gradient; not run (free-tier daily limits).

See also [MODEL_EXPERIMENTS.md](MODEL_EXPERIMENTS.md) (one row per run, raw examples, failure images).

## Harness sanity check and stronger-model check (2026-12-04)
**Is the harness the reason for the chance-level result? No bug found.** (1) The image is sent as an inline PNG part (~16 KB) before the text; (2) asked to describe the diagram, gemini-3.5-flash-lite listed all 8 equipment tags correctly on the two diagrams tried (so it sees the image) but misjudged valve states; (3) raw replies parse cleanly (parse rate 1.0); (4) image-mode and blind predictions differ on 97 of 238 tasks, so the two runs are not the same call. The "no" bias comes from the prompt: "Reply with JSON only" makes the model answer without reasoning (141/238 replies are "no").
New flag `evaluate --think` lets the model reason step by step before a final JSON line (cache key differs, so earlier results are untouched).

Small subset (`results/v2/subset3`, first 3 diagrams, 34 tasks). Free-tier quotas stopped every run early, so only the tasks that were actually answered count (n is tiny; 95% Wilson intervals are very wide):
| Model / prompt | Correct on the first 9 tasks | Correct on 21 answered tasks |
|---|---|---|
| gemini-3.5-flash-lite, JSON only | 3/9 | 9/21 |
| gemini-3.5-flash-lite, step by step | 6/9 | 14/21 |
| gemini-3.5-flash, step by step | **9/9** (CI 0.70–1.00) | not reached (daily quota) |
Reading, stated with its limits: the same tasks that a small model gets at chance with a direct answer are answered correctly (9/9, including both twins of one pair_state pair) by a stronger model that reasons. That is evidence the pipeline's answers are solvable from the image and the harness is sound; it is NOT a benchmark ranking (n=9, one run, 3 diagrams). gemini-3.1-pro / 2.5-pro are not available on this key's free tier (429/404); gemini-3.8-flash returned 503. A full-subset run of 3.5-flash needs more daily quota. Raw files: `results/v2/s3_*`.
