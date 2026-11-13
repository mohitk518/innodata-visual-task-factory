# Verified requirements — Innodata AI Hackathon 2026, Track 2 (Visual Task Factory)

Source: https://hack2skill.com/event/innodata — verified 2026-11-13 23:40 IST (public page, all tabs and FAQs expanded).
Machine-readable snapshot: `monitoring/snapshots/2026-11-13_event.json`.
Participant dashboard: **not yet verified** (see DASHBOARD_CHANGELOG.md).

## Event
| Item | Requirement | Status |
|---|---|---|
| Team | 3–4 members, 18+, solo not accepted | User reports registered, team of 3 — not yet confirmed on dashboard |
| Track | One track per team | Track 2 chosen (DECISION_LOG D-001) |
| Submission deadline | Sun 6 Dec 2026 | — |
| Explainer session | Thu 19 Nov 2026 | Attend; re-check requirements after |
| Finalists | 7–14 Dec (top 10–15); mentor connect 15 Dec; Grand Finale 20 Dec, New Delhi | — |

## Track 2 problem statement (paraphrased; see snapshot for exact wording)
- R1 Choose an image family + visual-understanding problem with meaningful practical impact.
- R2 Automated pipeline generating synthetic images, questions and verifiable reference answers.
- R3 Explain the application, why errors matter, how synthetic examples represent its visual challenges.
- R4 Every task requires visual understanding; image holds sufficient evidence.
- R5 Reliable answer-checking method; reference answers established/validated independently of the evaluated model.
- R6 Evaluate frontier multimodal models; investigate strengths and weaknesses.

## Judging (indicative weights)
| Criterion | Weight | What the jury looks for (Track 2) | How we address it |
|---|---|---|---|
| Implementation | 25% | Pipeline runs end to end, reusable beyond one example | `python -m isofactory generate` — any seed, any count, configurable difficulty |
| Validity | 25% | Visual dependence, sufficient evidence, independent verification | Ground truth from graph + independent pixel parser (100% agreement so far) + minimal-pair twins + planned blind baseline |
| Variation | 20% | Vary visual relationships / reasoning, not count | 5 families: trace, enumerate, counterfactual, cut-set, minimal pair; difficulty knobs (crossings, size) |
| Originality | 15% | Design choices, scope, resource use, honest limitations, quality of findings | See ORIGINALITY_RESEARCH.md, TECHNICAL_RISKS.md |
| Impact | 15% | Application, why errors matter, scoring separates right/wrong, demo | Lockout/tagout isolation; strict JSON scoring, no LLM judge |

## Submission contents
- [ ] Runnable source code + setup/run instructions
- [ ] Sample outputs judges can inspect
- [ ] Validation evidence (tests and results)
- [ ] Technical explanation (incl. reused components, manual steps, limitations)
- [ ] Demo (scoring separates right from wrong)
- [ ] No API keys or secrets anywhere in the submission

## Not yet available (organisers release to registered participants)
Target models, rules, interface specification, submission format. **Blocker** until the dashboard is read.
