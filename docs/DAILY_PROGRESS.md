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

## 2026-11-14 (Sat) — day
- Dashboard verified: registered, NO TEAM yet; submission form fields recorded; deadlines 6 Dec 4:06 PM (team) / 11:59 PM IST (submission).
- Deep research report (originality audit): closest prior work TopoPID-VQA (arXiv 2609.05880); valve-state/check-direction/LOTO/cut-set/single-valve twins/pixel re-derivation not found in sources reviewed. Originality risk: medium.
- 12:13 IST: user emailed support+innodata@hack2skill.com asking when/how model API access + credits are issued, target models, whether team formation is a prerequisite, and usage rules. Awaiting reply.
- 14:11 IST: organiser reply #1 (Simarjit Mukherjee, Hack2skill): AI model credits are reserved for FINALIST teams only; none shared now; solve tracks with own tools.
- 14:34 IST: organiser reply #2 (VERIFIED by screenshot): (1) own API keys, free-tier APIs and open-source models (e.g. Qwen-VL) are completely acceptable — document models/libraries/tools, no secrets in code; (2) teams may choose target models themselves for the prototype round if documented; (3) 100–200 tasks per model is completely acceptable — jury values a working, repeatable pipeline, solid validation evidence and an honest statement of scope/limitations over volume. Explainer session confirmed Thu 19 Nov 2026.
