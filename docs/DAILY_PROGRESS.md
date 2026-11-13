# Daily progress

## 2026-11-13 (Fri) — night session
- Read the full public event page; captured baseline snapshot.
- Checked dashboard: Innodata not listed on the signed-in Hack2skill account (blocker).
- Chose Track 2; first prior-art scan; selected P&ID isolation concept.
- Created private GitHub repo via the browser; workspace not yet authorised to push (blocker).
- Built v0: generator, router, renderer, solver, 5 question families, pixel verifier, scoring, CLI.
- Validation: 226/226 tasks agree with independent pixel verifier; 10 unit tests pass.

## 2026-11-14 (Sat) — early hours
- Prior-art: PIDQA (no images to the LLM; no valve state/isolation/counterfactuals), TopoPID-VQA (NeurIPS 2026 poster, image-only 36.7–41.3%), ChatP&ID, VisionGraph, TraversalBench, NaturalBench/MMVP. ORIGINALITY_RESEARCH.md rewritten with gap table.
- v1 generator/renderer: 7 equipment types, 3 shapes, gate/ball/check valves, instruments, style variation.
- Directed flow + LOTO isolation; 7 families; balancer; two minimal-pair kinds.
- Verifier v1 parses question text; mutation tests; found & fixed cross-process nondeterminism.
- samples/v1: 740 tasks, 740/740 verifier agreement, balanced.
- Evaluation framework + analysis + baselines. Real model eval BLOCKED (no keys).
- Event page: WebFetch returns empty JS shell; Chrome extension not reachable from mobile → monitor prompt updated.
