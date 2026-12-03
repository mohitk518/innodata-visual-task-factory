# Honest self-evaluation — 2026-12-03 (before real-model results)
Rule: nothing is submitted while any criterion is < 9/10. Scores below are the author's own estimate, not a prediction of jury scores.

## A. Public-page rubric
| Criterion (weight) | Score | Why not higher | Fix path |
|---|---|---|---|
| Working Implementation (25) | 8.0 | No live API run yet; Dockerfile written but never built (no Docker daemon in my sandbox; clean-venv install + 34 tests pass, harness tested against a local fake API server) | Mohit runs `docker build`/`docker run`; one real model run |
| Accuracy & Validation (25) | 8.0 | Verifier shares the drawing legend with the renderer; no human check yet; verifier only valid on lossless PNG (agrees 134/134 on clean, 60/134 on JPEG40/half-size) | `tools/human_check.py` form answered by a person (target ≥ 95% agreement); say plainly that perturbation runs are stress tests |
| Meaningful Variation (20) | 7.0 | 100 distinct topologies and 7 question families, but ONE visual style, one domain | legend-flip twins, locked valves, double block-and-bleed, second style (needs verifier work) |
| Originality & Engineering (15) | 8.0 | Prior art exists (TopoPID-VQA); novelty is the combination, claimed narrowly | land at least two planned additions |
| Practical Impact & Clarity (15) | 6.0 | No deck, no demo video, no real findings on model strengths/weaknesses | needs real model results, then deck (11-slide template) + walkthrough video |

## B. Report-doc rubric
| Criterion | Score | Note |
|---|---|---|
| Implementation & Repeatability | 8.0 | deterministic (cross-process test), key-free `scripts/demo.sh` (1 min), pipeline is automated; Docker untested |
| Validity & Validation Evidence | 8.0 | 740/740 pixel agreement; 176/176 mutations (found and fixed a real bug); text-only leakage ≈ chance (permutation test); failure cases + manual fix documented |
| Task Quality & Novelty | 7.5 | tasks are solvable only from the image per the verifier; single style limits variation |

## Track 2 checklist
- Needs vision: text-only classifier on question text is not above a permutation null (results/v1/leakage_baseline.json). Blind-model check needs a key.
- Image has sufficient evidence: pixel verifier answers 740/740 from pixels + question only (clean PNG).
- Reference answer independent of evaluated model: yes (graph solver + pixel verifier; no model involved). Independent of the drawing convention: no — human check pending.
- Strengths/weaknesses of frontier models: harness, attribution and pair metrics ready; **zero real findings**.

## Below 9 (all of them) and what blocks each
1. Impact & clarity 6.0 — blocked on API key (results) → deck/video.
2. Variation 7.0 — not blocked; ~1 day of work.
3. Task quality 7.5, Implementation 8, Validation 8, Originality 8 — partly blocked on key / Docker build / a person.


## Update 2026-12-03 (late): v2 profile built without any API key
Added locked valves (orange lock square; locked valves excluded from operable cut sets), double block isolation (min-cost path), legend-flip twins (byte-identical image, inverted legend, answer flips), pair_dbb. Evidence: samples/v2 = 100 diagrams / 292 images / 1131 tasks, 1131/1131 pixel-verifier agreement; 49 tests pass (brute-force DBB check, lock add/remove pixel mutations, v1 layouts unchanged); text-only leakage not above chance.
| Criterion | before | now | still missing |
|---|---|---|---|
| Meaningful Variation (20) | 7.0 | 8.0 | still ONE drawing style and ONE domain; no scan-noise/second visual style |
| Task Quality & Novelty | 7.5 | 8.0 | same |
| Originality & Engineering (15) | 8.0 | 8.0 | legend-flip twins and double-block are not found in the prior art reviewed (absence of evidence only) |
Everything else unchanged. Nothing is at 9 yet.
