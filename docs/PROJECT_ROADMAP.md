# Roadmap (deadline: Sun 6 Dec 2026)

| Window | Goal | Status |
|---|---|---|
| 13 Nov | Requirements, concept, v0 generator/renderer/verifier/tests | Done (tag `v0`) |
| 14 Nov | v1: diversity (7 equipment types, 3 shapes, 3 valve kinds, instruments, style), check valves + directed flow, LOTO isolation semantics, 7 families, balancer, 2 minimal-pair kinds, question-text-only verifier, mutation tests, evaluation framework, misreading attribution, prior-art update | **Done** |
| 15–19 Nov | **Get model access** (organiser credits / own keys) → pilot eval on 1 model, 100 tasks; blind + perturbation runs; attend explainer 19 Nov and re-check requirements | Blocked on keys |
| 20–26 Nov | Full eval on ≥3 frontier VLMs; repeats for reproducibility; failure analysis report; difficulty curves | |
| 27 Nov–2 Dec | Realism variant (monochrome ISA-style symbols) + shape-based verifier; demo (CLI → HTML viewer showing image, question, model answer, gold, verdict, misreading); technical report | |
| 3–5 Dec | Freeze; clean-clone reproducibility run; dependency audit; secret scan; submission package | |
| 6 Dec | Submit | |

## Next concrete tasks
0. **Team:** create or join the team on the dashboard (closes Sun 6 Dec 4:06 PM IST) — user action.
0b. New deliverables from the dashboard form: demo video link, PDF deck ≤5 MB, public GitHub repo, brief/stack texts (drafted).
1. **Blocker:** model API access (organiser-provided or own keys as env vars).
2. **Blocker:** read the participant dashboard (registered teammate's Hack2skill login).
3. **Blocker:** give the Claude GitHub app access to `innodata-visual-task-factory`; push.
4. Re-run the deep prior-art research (usage limit).
5. Demo viewer (static HTML generated from predictions).
6. Monochrome/ISA realism variant.
