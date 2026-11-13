# Implementation status (checkpoint)

Last updated: 2026-11-14 ~01:30 IST · last commit: see `git log`

| Component | State | Evidence |
|---|---|---|
| Generator v1 (7 equipment types, 3 shapes, sizes, junctions 0–4, gate/ball/check valves, instruments, style variation, deterministic across processes) | Working | tests/test_core.py |
| Renderer v1 (tag auto-fit, legible-tag guarantee) | Working | samples/v1/images |
| Solver: directed flow + LOTO isolation | Working | tests |
| Question families (7) + dataset balancer | Working | samples/v1/validation_report.json |
| Pixel verifier v1 (question text + pixels only; check-valve direction from pixels) | Working, 740/740 | samples/v1 |
| Mutation tests (erase pipe / paint valve / join crossing) | Passing | tests/test_mutations.py |
| Evaluation framework (Anthropic / OpenAI-compatible / Gemini adapters via env keys, cache, blind, perturbations, repeats) | Working with baselines; real models blocked on keys | results/v1 |
| Analysis (CIs, balanced acc, pair accuracy, image-insensitivity, difficulty buckets, misreading attribution, repeat agreement) | Working | results/v1/BASELINES.md |
| Demo viewer | Not started | — |
| Monochrome ISA variant | Not started | — |

**Resume from:** PROJECT_ROADMAP.md "Next concrete tasks".
