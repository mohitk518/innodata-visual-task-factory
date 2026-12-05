# Model experiments log (every real model call made so far)
Provider: Google Gemini API, free tier, key in an environment variable only (never in files, logs or commits). All runs at temperature 0, 1 repeat. CI = 95% Wilson interval. Summary and context: [BENCHMARK_RESULTS.md](BENCHMARK_RESULTS.md). Raw files are under `results/v2/`.

| # | Model | Prompt mode | Tasks answered | Result (95% CI) | Shortfall | What we did | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | gemini-3.5-flash-lite | JSON only, with image | 238 / 238 (20 diagrams) | macro acc **0.407**; per-family e.g. flow 0.55 (0.34–0.74), isolate_ops 0.00 (n=8) | at chance; says "no" on 141/238; same answer to both twins on 90–100% of pairs | harness sanity check (below); added `--think` | `results/v2/gemini_gemini-3.5-flash-lite/predictions.jsonl`, `results/v2/REPORT_gemini_gemini-3.5-flash-lite.md` |
| 2 | gemini-3.5-flash-lite | JSON only, **blind** (no image) | 238 / 238 | macro acc **0.472** | not meaningfully different from #1 (n=238, within noise) | none needed: shows text alone gives no signal beyond chance | `results/v2/gemini_gemini-3.5-flash-lite-blind/` |
| 3 | baselines (no model) | random / always-yes / always-no | 238 | 0.483 / 0.469 / ~0.47 | — | reference lines for chance | `results/v2/gemini_gemini-3.5-flash-lite-base-*/` |
| 4 | gemini-3.5-flash-lite | `--think` (step by step) | 21 of 34 answered (13 stopped by 429 daily quota) | **14/21** correct (0.67; CI 0.45–0.83) vs 9/21 for #1 on the same 21 tasks; on first 9 tasks 6/9 vs 3/9 | quota; tiny n | reported only answered tasks; failed calls are not cached, rerun resumes | `results/v2/s3_flashlite_think/` |
| 5 | gemini-3.5-flash | `--think` | 9 of 34 answered (20/day free quota, 5 rpm) | **9/9** (CI 0.70–1.00), incl. both twins of one pair_state pair | quota; tiny n; one subset; run was stopped by me after no progress | scored from cache with the harness' own cache key | `results/v2/s3_flash_think/cache.jsonl` |
| – | gemini-3.1-pro-preview, gemini-pro-latest | probe, 1 call | 0 | HTTP 429 (no free-tier quota) | not available on this key | none | — |
| – | gemini-2.5-pro | probe | 0 | HTTP 404 (unavailable to new users) | — | — | — |
| – | gemini-3.8-flash | probe | 0 | HTTP 503 (demand) | — | not retried | — |

## Harness sanity check (why we believe the chance-level result is the model, not the harness)
- Image sent as inline PNG part (~16.7 KB), mime `image/png`, placed before the text.
- "Describe this diagram" test on `plant_02000.png`: lists all 8 equipment tags correctly (C-301, C-337, C-367, C-388, D-357, D-380, P-304, P-346); valve tags were read, but on this image it called all three hand valves open, which matches the truth (HV-11/12/13 open, NRV-10 check). On the twin image it called HV-11 and HV-13 closed (truth for the twin was not printed in this check, so no claim is made about it). Valve-state reading is where the tasks later fail.
- Parsing: all replies parse (rate 1.0). Image-mode and blind predictions differ on 97/238 tasks.
- Cause of the "no" bias: the prompt asks for JSON only, so there is no reasoning step.

## Raw response examples (verbatim from the files)
1. JSON-only wrong answer, task `02000-02-whatif` (gold "no"): reply ` ```json {"answer": "yes"} ``` ` — no reasoning at all.
2. JSON-only, twin pair `02000-07-pair_state` (gold yes) and `02000-08-pair_state` (gold no): the model answered "yes" for both (`images/plant_02000.png` vs `images/plant_02000_pair_state.png`): image-insensitive.
3. flash-lite `--think`, task `02000-01-reach_set` (gold `[]`): it reasons that "NRV-10 points away from C-388" and answers `["D-380","P-346"]` — wrong direction reading of the check valve (the most common attributed misreading: reverses_check_valves 19).
4. gemini-3.5-flash `--think` (correct): "Any fluid attempting to leave C-388 would need to move from left to right through NRV-10, which is blocked by the check valve ... fluid cannot leave C-388 to reach D-357." → `{"answer": "no"}`.

## Failure images
- `samples/v2/images/plant_02000.png` (tasks 02000-01 … 02000-06 failed by #1)
- `samples/v2/images/plant_02000_pair_state.png` (twin: one valve state changed; #1 answered 02000-08 wrongly)

## Honest limits
n is small everywhere except #1–#3; no run has repeats; free-tier quotas decide what could be run; one provider only. These rows support "the tasks are solvable from the image and the harness is sound; a small model fails mainly on valve state, check direction and the flipped legend", not any ranking of models.


## 2026-12-05: relay-ladder and single-line domains (gemini-3.5-flash-lite, free tier, temperature 0, one reply per task)
Run with `scripts/run_eval_ladder.sh` and `scripts/run_eval_sld.sh`; reports in results/ladder/REPORT_*.txt and results/sld/REPORT_*.txt; Wilson 95 % intervals.

| Domain | n | Image | Blind (no picture) | Random baseline | Always-yes | Twin pairs both correct (image) |
|---|---|---|---|---|---|---|
| Relay ladder (all tasks) | 90 | 40 / 90 = 0.444 (0.346-0.547) | 45 / 90 = 0.500 | 40 / 90 = 0.444 | 0.500 | 2 / 20 |
| Single-line (subset of 4 plants) | 47 | 24 / 47 = 0.511 (0.372-0.647) | 26 / 47 = 0.553 | 28 / 47 = 0.596 | 0.468 | 0 / 6 |

Reading: on both domains this small model is indistinguishable from chance and from its own blind answers. That says the tasks are not solved by guessing from the text, and that a small model does not read these drawings; it does not rank models (one model, one run, small n).

**Second model size not completed.** gemini-3.5-flash returned HTTP 429 (free-tier quota exceeded) after 31 of 90 ladder calls and 1 single-line call. I stopped it, as agreed (no billing). The partial caches are kept under results/ladder/gemini_gemini-3.5-flash and results/sld/gemini_gemini-3.5-flash* for the record; they are incomplete and not reported as results.

**Re-check 2026-12-05 08:40 IST:** gemini-3.5-flash still returns HTTP 429 (free-tier quota exceeded), so the ladder and single-line flash runs (image and blind) remain unfinished. Nothing was billed and nothing was reported from the partial caches.

## 2026-12-05: second-model attempts, all blocked (nothing reported as a result)
- **gemini-3.8-flash:** 29 calls were answered before HTTP 429 (free-tier quota; my parallel burst probably used it up): P&ID image 5, P&ID blind 7, ladder image 9, ladder blind 8. Far too few to report. A resumable watcher (`tools/model_run_watch.sh`, cache resume, progress in results/model_run_progress_gemini-3.8-flash.json) keeps retrying; a result will be written only if all four runs complete.
- **gemini-3.7-flash, gemini-3.6-flash, gemini-3.5-flash:** HTTP 429 at the first call. Only gemini-3.5-flash-lite has a quota large enough for the runs in this repo.
- **Open model on CPU (`local:` provider added to isofactory/evaluate.py, SmolVLM-500M-Instruct tried):** the model weights are on cdn host us.aws.cdn.hf.co, which this workspace's network allowlist blocks (HTTP 403 from the proxy), so the weights could not be downloaded and no run happened. To unblock: allow *.hf.co in the workspace network settings, then `python -m isofactory evaluate --tasks results/v2/subset20/tasks.jsonl --model local:HuggingFaceTB/SmolVLM-500M-Instruct --out results/v2/local_smolvlm-500m --limit 30` (and `--blind`). The provider code is untested end to end.
