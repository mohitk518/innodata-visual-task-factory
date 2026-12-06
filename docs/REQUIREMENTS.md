# Verified requirements — Innodata AI Hackathon 2026, Track 2 (Visual Task Factory)

Source: https://hack2skill.com/event/innodata — verified 2026-11-13 23:40 IST (public page, all tabs and FAQs expanded).
Event page read on 2026-11-13 (snapshot files removed from the repository, they held a personal email address).
Participant dashboard: **not yet verified** (dashboard facts are in REQUIREMENTS_TRACEABILITY.md).

## Event
| Item | Requirement | Status |
|---|---|---|
| Team | 3–4 members, 18+, solo not accepted | Account registered (verified 14 Nov). **No team created/joined yet — team formation closes Sun 6 Dec 4:06 PM IST** |
| Track | One track per team | Track 2 chosen (DECISION_LOG D-001) |
| Submission deadline | Sun 6 Dec 2026, **11:55 PM IST** (dashboard) | — |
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

## Dashboard submission form (verified 2026-11-14)
| Field | Constraint | Status |
|---|---|---|
| Challenge | select Visual Task Factory | — |
| Prototype brief | ≤ 1024 chars | see docs/SUBMISSION_TEXT.md |
| Technology stack | ≤ 1024 chars | see docs/SUBMISSION_TEXT.md |
| GitHub **public** repository link | must be public | repo currently private; push access not granted |
| Demo video link | required | not started |
| Solution deck | PDF ≤ 5 MB | not started |
The form also asks for feedback on an "AI Evaluation Score", suggesting submissions are screened by an automated AI scorer → README, brief and deck must state the criteria evidence explicitly.

## Not yet available (organisers release to registered participants)
Target models, rules, interface specification, submission format. **Blocker** until the dashboard is read.

## Organiser clarifications by email (2026-11-14, Simarjit Mukherjee, Hack2skill support)
- AI model credits: finalist teams only, shared later. Prototype round: use own tools.
- Own API keys / free tiers / open-source models (e.g. Qwen-VL): allowed; document every model, library and tool in the technical explanation; no keys or secrets in submitted code.
- Target models: our choice for the prototype round, if documented.
- Evaluation size: 100–200 tasks per model is acceptable. Jury priorities: working repeatable pipeline that generalises, solid validation evidence, honest scope and limitations.
- Problem Statement Explainer: Thu 19 Nov 2026.
