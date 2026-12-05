# Self-evaluation: current scorecard (2026-12-05 evening IST, after checker A tag fix, seed 101000 test, video v5)

Honest, not inflated. Jury weights from the event page: Working 25, Accuracy & Validation 25, Meaningful Variation 20, Originality & Engineering 15, Practical Impact & Clarity 15. Older scorecards are kept unchanged under **History** at the bottom.

## Jury criteria (my estimate; the jury decides)
| Criterion | Max | Now | Target | Missing |
|---|---|---|---|---|
| Working Implementation | 25 | 23.3 | 24.4 | nothing else runs-wise (CI green: Docker build, fresh clone, 57 tests) |
| Accuracy & Validation | 25 | 23.7 | 24.8 | human check of 28 tasks (Mohit); multi-model evaluation (one small model only); checker B 1131/1131 was tuned on its own misses, but 1270/1270 on 120 fresh plants (same generator, same style); both checkers share an author and the public legend |
| Meaningful Variation | 20 | 19.6 | 19.5 | third domain (ladder logic) is small: 10 plants, 90 tasks, no model run; parallel trains and nested isolation not built |
| Originality & Engineering | 15 | 14.1 | 15 | prior work read from abstracts and snippets only (docs/PRIOR_WORK.md); no real scans |
| Practical Impact & Clarity | 15 | 12.8 | 15 | voice-over on the video (Mohit); no real user; no human-check result on the slides |
| **Total** | 100 | **93.5** | | |

Evidence for each change since 93.0 (nothing else moved; Variation 19.6 and Originality 14.1 unchanged because no new evidence for them):
- Working +0.1: CI green on the new commits (Docker build, key-free run, 57 passed 2 skipped, fresh clone); pytest passes after the checker A change.
- Accuracy +0.2: checker A tag-reading fix made on seed 98000 only (tag sets 256 / 263 -> 263 / 263), then one run on a never-used seed 101000: A 1076 / 1076 tasks, 272 / 272 tag sets (docs/VALIDATION.md). Not more, because it is one run of one generator by the same author; A's earlier 1051 / 1054 on seed 99000 stays as reported; checker B on 101000 got 1074 / 1076 (two tag-reading misses in B, its OCR untouched), so B did not improve; no human check yet.
- Impact +0.2: measured throughput and cost statement (docs/THROUGHPUT.md: 202 tasks in 1.4 s generation, about 70 tasks per minute with independent verification, no API cost; model-run cost not recorded). Not more: still no real user, no human-check result, video still has no voice.

## Own scores per artifact (out of 10)
| Artifact | Score | Evidence and what holds it back |
|---|---|---|
| Code | 9.2 | three domains, 57 tests pass, CI green (Docker build, key-free run, fresh clone); checker A tag fix tested on a new seed; 10 would need model runs on the new domains and a larger check of both checkers |
| Docs | 9.4 | README first screen, traceability with the official text, consistency script (check_numbers), VALIDATION and THROUGHPUT with commands and files; held back by the human check not done and long history files |
| Deck | 9.2 | 21 pages, 1.39 MB PDF, a demo-video slide and a summary slide, numbers checked by script; held back by no human-check result or user-evidence slide, dense appendix slides (A, C, D, E, G, H), small twin images |
| Video | 9.4 | v5, 3:43, real recording, details below; held back by no voice-over yet (Mohit), Docker shown as a CI log not run live, no real user |

## Video v5 (results/demo_video.mp4, 3:43, silent)
Recorded 2026-12-05: terminal font 34 px at 1080p, README and validation pages zoomed 1.8x, real commands and files, three long waits sped up 6x and labelled, no key or machine name on screen. Score 9.4 / 10 (v4 9.3, v3 9.2, v2 9.0). What changed in v5: the Variation section now shows all three domains side by side with one real sample task and its checked answer each (P&ID flow: no; single-line energized: yes; ladder energized: yes), then the twin pair; about 20 s of content, about 26 s with its title card. The Originality section is about 30 s and the Impact section about 35 s (I aimed for 15-20 s each and did not get there). I did not reach 9.5 and do not claim it.

| Criterion | Video evidence | /10 |
|---|---|---|
| Working | repo, git log, live generate with verification, CI log lines for Docker build, key-free run and 57 passed | 9.5 |
| Accuracy and validation | mutation sweep live, validation page zoomed on the checker A fix, unseen seeds on the card | 9.5 |
| Meaningful variation | three domains side by side with a real task and answer each, twin pair, legend-flip card | 9.4 |
| Originality and engineering | two-checker card, verify_b.py source on screen, prior-work slide | 9.0 |
| Practical impact and clarity | throughput commands run live (1.4 to 2.2 s for 202 tasks, several runs), THROUGHPUT.md, cost statement, pending list | 9.0 |

## What only Mohit can do
Voice-over for the video (text and timings in docs/VOICEOVER.md), the 28-task human check (`human_check_v2.html`), rotating the Gemini key (it was pasted in chat), making the repository public if wanted, final submission on the Participant Dashboard before 6 Dec 11:55 PM IST.

---

# History

### History: earlier notes of 2026-12-05 (kept as written)
Changes since the last scorecard: Gemini results are now inspectable in one HTML report (all 238 replies tied to prompt and image by cache key; call time, API model version and run commit were never recorded); robustness table is complete (combined scan is mixed: 24-33 plain vs 29-30 robust of 67); counted submission text and a video script exist; fresh-clone pytest passes and CI Docker is green. Nothing here adds model evidence beyond the one small run, so Accuracy and Impact move only a little.

Since 03:00: checker B on 150 more fresh plants 1604 / 1621 (not 100 %, reported as is); flash-lite on ladder (0.444) and single-line subset (0.511), both near chance; flash hit its free quota, so there is still no second model size; README quickstart with real output. Deck stays at 9.1, not 9.5: it has no video, no user evidence and several slides still carry more text than a pure visual slide.

2026-12-05 morning: stale 'video pending' wording fixed; video re-recorded (9.0); deck now 21 pages with a lighter summary slide and a demo-video slide (9.2, not 9.5: some appendix slides are still dense, and there is no voice-over or user evidence); checker B misses diagnosed on a separate set (99.0 %, all tag-reading errors, nothing tuned); flash still over quota. Artifact scores out of 10: Code 9.2, Docs 9.4, Deck 9.2, Video 9.0.

### History: video v4 scorecard (3:45, 9.3 / 10)
CI log clip, zoomed pages, separate Originality (about 30 s) and Impact (about 40 s) sections; per criterion: Working 9.5, Accuracy 9.5, Variation 9.0, Originality 9.0, Impact 9.0.


## Honest self-evaluation — 2026-12-03 (before real-model results)
Rule: nothing is submitted while any criterion is < 9/10. Scores below are the author's own estimate, not a prediction of jury scores.

### A. Public-page rubric
| Criterion (weight) | Score | Why not higher | Fix path |
|---|---|---|---|
| Working Implementation (25) | 8.0 | No live API run yet; Dockerfile written but never built (no Docker daemon in my sandbox; clean-venv install + 34 tests pass, harness tested against a local fake API server) | Mohit runs `docker build`/`docker run`; one real model run |
| Accuracy & Validation (25) | 8.0 | Verifier shares the drawing legend with the renderer; no human check yet; verifier only valid on lossless PNG (agrees 134/134 on clean, 60/134 on JPEG40/half-size) | `tools/human_check.py` form answered by a person (target ≥ 95% agreement); say plainly that perturbation runs are stress tests |
| Meaningful Variation (20) | 7.0 | 100 distinct topologies and 7 question families, but ONE visual style, one domain | legend-flip twins, locked valves, double block-and-bleed, second style (needs verifier work) |
| Originality & Engineering (15) | 8.0 | Prior art exists (TopoPID-VQA); novelty is the combination, claimed narrowly | land at least two planned additions |
| Practical Impact & Clarity (15) | 6.0 | No deck, no demo video, no real findings on model strengths/weaknesses | needs real model results, then deck (11-slide template) + walkthrough video |

### B. Report-doc rubric
| Criterion | Score | Note |
|---|---|---|
| Implementation & Repeatability | 8.0 | deterministic (cross-process test), key-free `scripts/demo.sh` (1 min), pipeline is automated; Docker untested |
| Validity & Validation Evidence | 8.0 | 740/740 pixel agreement; 176/176 mutations (found and fixed a real bug); text-only leakage ≈ chance (permutation test); failure cases + manual fix documented |
| Task Quality & Novelty | 7.5 | tasks are solvable only from the image per the verifier; single style limits variation |

### Track 2 checklist
- Needs vision: text-only classifier on question text is not above a permutation null (results/v1/leakage_baseline.json). Blind-model check needs a key.
- Image has sufficient evidence: pixel verifier answers 740/740 from pixels + question only (clean PNG).
- Reference answer independent of evaluated model: yes (graph solver + pixel verifier; no model involved). Independent of the drawing convention: no — human check pending.
- Strengths/weaknesses of frontier models: harness, attribution and pair metrics ready; **zero real findings**.

### Below 9 (all of them) and what blocks each
1. Impact & clarity 6.0 — blocked on API key (results) → deck/video.
2. Variation 7.0 — not blocked; ~1 day of work.
3. Task quality 7.5, Implementation 8, Validation 8, Originality 8 — partly blocked on key / Docker build / a person.


### Update 2026-12-03 (late): v2 profile built without any API key
Added locked valves (orange lock square; locked valves excluded from operable cut sets), double block isolation (min-cost path), legend-flip twins (byte-identical image, inverted legend, answer flips), pair_dbb. Evidence: samples/v2 = 100 diagrams / 292 images / 1131 tasks, 1131/1131 pixel-verifier agreement; 49 tests pass (brute-force DBB check, lock add/remove pixel mutations, v1 layouts unchanged); text-only leakage not above chance.
| Criterion | before | now | still missing |
|---|---|---|---|
| Meaningful Variation (20) | 7.0 | 8.0 | still ONE drawing style and ONE domain; no scan-noise/second visual style |
| Task Quality & Novelty | 7.5 | 8.0 | same |
| Originality & Engineering (15) | 8.0 | 8.0 | legend-flip twins and double-block are not found in the prior art reviewed (absence of evidence only) |
Everything else unchanged. Nothing is at 9 yet.


### Update 2026-12-04: real Gemini run, palettes, deck — scores against the 9/10 rule and the target points
Evidence added: real run gemini-3.5-flash-lite on 238 tasks (0 API errors; image 0.407 / blind 0.472 / random 0.483); harness sanity check passed (image reaches the model as inline PNG; model reads all 8 equipment tags on 2 diagrams; parsing correct; image vs blind predictions differ on 97/238 tasks); second and third visual style (warm, blueprint) verified: samples/v2 **1131/1131**, mutation sweeps 85/85 per new palette; OCR voting fix found by the warm sweep; 49 tests pass, 2 skipped; 11-slide deck draft; video script + shot list; ORIGINALITY addendum (b).

| Criterion (weight) | Own score /10 | Jury points (own estimate) | Target | What exactly is left |
|---|---|---|---|---|
| Working Implementation (25) | 8.5 | 21.3 | 24.4 | Docker image never built (no daemon here) — Mohit must run `docker build` + `docker run` once and we record the output; one clean-machine run of `run_eval.ps1` by Mohit's laptop already worked as the real run substitute |
| Accuracy & Validation (25) | 8.0 | 20.0 | 24.8 | Human check not answered (28-task form exists); renderer and verifier share the drawing legend (a person answering from images is the only fix); verifier valid on lossless PNG only; real-model results are one weak model |
| Meaningful Variation (20) | 8.5 | 17.0 | 19.5 | One domain only; no scan-noise or hand-drawn style (verifier is not noise-robust — would need new work and its own proof); a closely related second domain (e.g. instrument loops) not started |
| Originality & Engineering (15) | 8.0 | 12.0 | 15 | Differences from TopoPID-VQA are stated narrowly and from its poster/abstract only; full paper not read; no outside user or adopter |
| Practical Impact & Clarity (15) | 6.5 | 9.8 | 15 | Findings so far show a floor effect (weak model at chance); a stronger-model profile with repeats is missing; walkthrough video not recorded; deck must be exported as PDF ≤ 5 MB |
| **Total** | | **≈ 80 / 100** | ≈ 99 | |

Report-doc rubric: Implementation & Repeatability 8.5 (deterministic, automated, Docker unbuilt); Validity & Validation Evidence 8.0 (strong mutation + pixel agreement; human check missing); Task Quality & Novelty 8.0 (twins, legend flip, locks, double block, 3 palettes; one domain).

Honest status vs the rule "no criterion below 9": **nothing is at 9 yet**. The targets (24.4 / 24.8 / 19.5 / 15 / 15) are not reachable from here without the items in the last column: they need things I cannot do in this sandbox (Docker build, a human annotator, video recording) plus a stronger-model result. They are stated as targets, not as claims.


### Gap table 2026-12-04: what exactly is needed per criterion, and how many points each item is worth (my estimates, not jury scores)
Current own estimate ≈ 80/100 (21.3 / 20.0 / 17.0 / 12.0 / 9.8 on the weights 25/25/20/15/15).

**Working Implementation (25) — now 21.3, target 24.4 (+3.1)**
| Needed | Points | Who/what |
|---|---|---|
| `docker build` + `docker run` succeed on a machine with Docker; paste the log into docs | +1.5 | Mohit (or me once a daemon exists) — deferred by request |
| Fresh-clone run of `scripts/demo.sh` / `run_eval.ps1` on Mohit's Windows laptop recorded | +0.7 | Mohit |
| CI-style single command that runs generate → verify → tests → baseline report and exits non-zero on any mismatch | +0.5 | me (not started) |
| Stronger-model full run (needs daily quota) shows the harness at scale | +0.4 | quota |

**Accuracy & Validation (25) — now 20.0, target 24.8 (+4.8)**
| Needed | Points | Who/what |
|---|---|---|
| Human check: `human_check_v2.html` (28 tasks) answered by Mohit; ≥ 95% agreement or fix findings | +2.0 | Mohit (≈ 30 min) |
| Second human or second independent annotator on the same 28 tasks (separates my drawing standard from "the truth") | +1.0 | another person |
| Re-run classic mutation sweep after the OCR change; add mutation counts for locked/double-block questions | +0.8 | me (≈ 40 min CPU) |
| Wider real-model evidence with repeats (≥ 2 models, ≥ 2 repeats) | +1.0 | quota / paid key |

**Meaningful Variation (20) — now 17.0, target 19.5 (+2.5)**
| Needed | Points | Who/what |
|---|---|---|
| Closely related second domain (e.g. instrument loop or HVAC schematics) with its own verifier proof | +1.5 | me (≈ 1–2 days) |
| Scan-noise / hand-drawn style with a noise-robust verifier and proof | +0.7 | me; verifier currently fails on JPEG40 (60/134) |
| Larger sample (≥ 300 diagrams) regenerated and re-verified | +0.3 | me (CPU hours) |

**Originality & Engineering (15) — now 12.0, target 15 (+3.0)**
| Needed | Points | Who/what |
|---|---|---|
| Read the full TopoPID-VQA paper and revise the difference table from the paper itself | +0.8 | me |
| One measurement that only this design can produce, shown with a real model (e.g. legend-flip gap across 3+ models) | +1.2 | quota |
| Public repo with clean README and a reproducible release tag | +0.5 | Mohit's approval to make public |
| External validation (someone outside the team runs it) | +0.5 | Mohit |

**Practical Impact & Clarity (15) — now 9.8, target 15 (+5.2)**
| Needed | Points | Who/what |
|---|---|---|
| Walkthrough video recorded (script and shot list ready) | +2.0 | Mohit — deferred by request |
| Deck exported to PDF ≤ 5 MB and visually checked | +0.7 | Mohit/me |
| A real strengths-and-weaknesses profile: ≥ 2 models with CIs, per-family and twin results | +1.8 | quota |
| One concrete use-case page (how a plant-safety team or model vendor would use the pair metrics) | +0.7 | me |

Honest summary: items marked "me" add roughly +5 points in total; the rest depend on Mohit, a Docker host, a second annotator or model quota. Reaching every target is not possible from here.


### Update 2026-12-04 (night): README hook, VALIDATION.md, deck in the organiser order
Done: README opens with a 30-second what/why/how-to-run block, an example diagram with its twin and verified answers; `docs/VALIDATION.md` collects the evidence in one place (1131/1131, 740/740, mutation 176/176 + 85/85 + 85/85, twins, text-only baseline, perturbations, human-check table left EMPTY); deck is now 11 main slides in the organiser's order (Team/Problem/Leader, Brief, Opportunity/USP, Features, Process flow, Wireframes, Architecture, Technologies, Cost, Live prototype demo with the first finding, Requirements/links; exact title of the 11th to be confirmed from the dashboard) plus a 6-slide appendix.
New honest finding while writing VALIDATION.md: re-running the text-only leakage test on the regenerated samples/v2 (200 permutations) shows **whatif marginally above the null (0.634 vs 0.624, n=93)**; 10 of 11 families are not. It is reported in VALIDATION.md and on the requirements slide, not hidden. Not yet fixed: next step is to inspect which text/structure features carry it and rebalance.

| Criterion (weight) | before | now | change | Why |
|---|---|---|---|---|
| Working Implementation (25) | 21.3 | 21.3 | 0 | no new run/Docker |
| Accuracy & Validation (25) | 20.0 | 20.0 | 0 | evidence is easier to audit (+), but whatif leakage found (−) and the human check is still empty |
| Variation (20) | 17.0 | 17.0 | 0 | — |
| Originality & Engineering (15) | 12.0 | 12.0 | 0 | — |
| Practical Impact & Clarity (15) | 9.8 | 11.0 | +1.2 | README hook with diagram and verified Q/A, deck in template order with hook, users, demo and finding |
| **Total** | 80.1 | **≈ 81.3** | | |

What would move Accuracy most, in order: (1) the human check filled from the scorer (+2.0 if ≥ 95% agreement; also settles whether the shared drawing standard is right); (2) fixing the whatif leakage and re-running the leakage test (+0.5); (3) re-running the classic mutation sweep after the OCR change (+0.5). What would move Impact most: a recorded walkthrough video (+2.0), a stronger-model profile with repeats (+1.8), the deck PDF export checked by eye (+0.7).


### SCORECARD 2026-12-04 (after the template deck, leakage re-check, TopoPID-VQA full-text read, verify_all.sh, USE_CASES.md)
Corrections made today: the whatif "leakage" was an artefact of the probe that adds plant-structure counts; with question text only, 0 of 11 families are above the null (whatif 0.516). Task interface link on the dashboard is https://www.harborframework.com/ (Harbor = Track 1 tool; reference only for us). Deck PDF = 1,014,075 bytes (≈ 1.0 MB, limit 5 MB).

Jury points are my allocation of one estimate (21.6 / 20.3 / 17.0 / 12.5 / 11.3 = **82.7**) across the artefacts; the split is approximate. "Own" = my score out of 10 for the artefact itself.

| Artefact | Own /10 | Working /25 | Accuracy /25 | Variation /20 | Originality /15 | Impact /15 | Jury total | Report-doc rubric (Impl. & Repeat. / Validity / Task Quality) |
|---|---|---|---|---|---|---|---|---|
| Code (generator, renderer, solver, verifier, harness, tests, scripts) | 8.3 | 17.5 | 12.0 | 15.0 | 7.0 | 1.0 | 52.5 | 8.5 / 8.0 / 8.0 |
| Docs (README, TECHNICAL_EXPLANATION, VALIDATION, MODEL_EXPERIMENTS, ORIGINALITY, USE_CASES, MUTATION_EVIDENCE) | 8.2 | 3.5 | 8.0 | 1.5 | 5.5 | 4.8 | 23.3 | 8.0 / 8.0 / 8.0 |
| Template deck (PPTX + PDF, 11 slides + 3 appendix) | 7.8 | 0.6 | 0.3 | 0.5 | 0.0 | 5.5 | 6.9 | n/a / n/a / n/a |
| Video | **pending** (not made) | 0 | 0 | 0 | 0 | 0 | 0 | not scored |
| **All** | | **21.6** | **20.3** | **17.0** | **12.5** | **11.3** | **82.7** | **8.5 / 8.0 / 8.0** |
| Target | 9+ each | 24.4 | 24.8 | 19.5 | 15 | 15 | ≈ 99 | 9+ each |
| Gap | | −2.8 | −4.5 | −2.5 | −2.5 | −3.7 | −16.3 | −0.5 / −1.0 / −1.0 |

What is left to the target, per artefact (points are my estimates):
- **Code** (own 8.3 → 9): Docker build + run proven (+1.2 Working, Mohit); classic mutation sweep after the OCR change (running, +0.3 Accuracy); noise-robust verifier and a second domain (+2.0 Variation); a full-subset strong-model run (+0.3 Working).
- **Docs** (8.2 → 9): human-check table filled (+2.0 Accuracy, Mohit); a second annotator (+1.0); MODEL_EXPERIMENTS rows with ≥ 2 models and repeats (+1.0 Accuracy, +1.0 Impact; needs quota or a paid key); read TopoPID-VQA appendices A.10/A.11 to firm up the difference table (+0.3 Originality); public repo release tag (+0.5, Mohit's approval).
- **Template deck** (7.8 → 9): export from PowerPoint with the template fonts and check by eye (+0.5 Impact, Mohit); replace the demo slide's captured terminal text with a real screen recording still (+0.3); add model-profile numbers once more runs exist (+1.0).
- **Video**: record the walkthrough from `docs/DEMO_VIDEO_SCRIPT.md` (+2.0 Impact, Mohit; no Docker/video asked for now).
Unreachable from the sandbox alone: Docker build, human check, video, strong-model quota. Reaching every target is not possible without those.

### SCORECARD 2026-12-04 (evening): after Docker CI, second domain (SLD), robustness work, deck appendices D/E
Supersedes the short "Update 4 Dec" note that stood here before (its jury numbers did not follow from the table above; this one does). All points are my estimates, not jury scores.

What changed since 82.7: Docker CI is green on GitHub Actions (build + key-free demo with network off + pytest; it caught a real bug, a missing font in the image); classic mutation sweep re-run 176/176 after the OCR change; second domain (electrical single-line, different semantics) with 506 tasks, independent checker 506/506, pixel-edit mutation tests 1051/1051 (169 flipped an answer); robustness work is only partly positive (see below); deck gained Appendix D (SLD) and E (why it is new); README gained "who uses it and why".

| Artefact | Own /10 | Working /25 | Accuracy /25 | Variation /20 | Originality /15 | Impact /15 | Jury total |
|---|---|---|---|---|---|---|---|
| Code (+ SLD domain, CI workflow, scripts, tests) | 8.7 | 18.4 | 12.9 | 16.4 | 7.6 | 1.0 | 56.3 |
| Docs (README, VALIDATION, SLD_DOMAIN, ORIGINALITY, ...) | 8.4 | 3.5 | 8.2 | 2.1 | 5.6 | 5.0 | 24.4 |
| Template deck (11 + 5 appendix slides) | 8.2 | 0.6 | 0.0 | 0.0 | 0.0 | 5.6 | 6.2 |
| Video | pending (not made, by plan) | 0 | 0 | 0 | 0 | 0 | 0 |
| **All** | | **22.5** | **21.1** | **18.5** | **13.2** | **11.6** | **86.9** |
| Target | 9+ each | 24.4 | 24.8 | 19.5 | 15 | 15 | ~99 |
| Gap | | -1.9 | -3.7 | -1.0 | -1.8 | -3.4 | -12.1 |

Robustness (honest): clean images 67/67 in robust mode; on a 67-task sample the optional robust mode is worse than plain for blur (30 vs 34) and 1-degree rotation (41 vs 65) and equal for JPEG q40; the noise rows are still pending. I give no Variation credit for robustness. Robust mode stays off by default.

Why not 9+ (what is left, and who can do it):
- **Working (-1.9):** a full-subset strong-model run on both domains; Mohit's decision on the Gemini key; video (deferred by plan); Docker is no longer a blocker.
- **Accuracy (-3.7):** Mohit's human check of the 28 tasks (+2.0) and a second annotator (+1.0); the human check does not cover the SLD domain; checker and answer key were written by one author, so shared misreadings of the rules are possible.
- **Variation (-1.0):** a noise-robust verifier that actually wins (not achieved); SLD has one topology family and one palette.
- **Originality (-1.8):** the TopoPID-VQA appendices A.10/A.11 were not read; the comparison rests on what was readable; no claim of "first".
- **Impact (-3.4):** no user evidence (no practitioner has used it), model results are small and one model family, no video, public release not decided.
Own-score 9+ is reached for none of the artefacts; the remaining gaps are mostly outside what the sandbox alone can do.

### Per criterion: exactly what is missing to the target, and who can do it (2026-12-04, evening)
"Sandbox" = I can do it here; "Mohit" = needs a human decision, a key, or a recording.

| Criterion | Now -> target | Missing item | Sandbox | Mohit / video |
|---|---|---|---|---|
| Working | 22.5 -> 24.4 | (a) fresh-clone job in CI is green (done); (b) a strong-model run over a full subset on both domains; (c) walkthrough video; (d) Gemini key decision | CI, README quickstart, demo GIF (done); runs only with a key | key, video |
| Accuracy | 21.1 -> 24.8 | (a) human check of 28 tasks and a second annotator (+3.0); (b) the SLD domain in the human check; (c) a verifier that is robust to scans (not achieved: robust mode mixed, off by default); (d) a checker written by someone other than the key's author | (b), (c) partly | (a), (d) |
| Variation | 18.5 -> 19.5 | scan-robust verifier that wins; more topology families or palettes in SLD; a third domain (HVAC) | all three, at real cost | none |
| Originality | 13.2 -> 15 | read TopoPID-VQA appendices A.10/A.11 and PIDQA/ChatP&ID in full; a user-visible novelty claim that survives that reading | partly (reading) | judgement on claims |
| Impact | 11.6 -> 15 | video (+2.0); one practitioner or reviewer who used it; two or more models with repeats; public release | model runs need a key; release needs approval | video, user evidence, release |
Not reachable from the sandbox alone: human check, video, key, user evidence. I do not expect every target to be reached.

### SCORECARD 2026-12-04 (late evening, after fresh-clone CI, both-domain validation summary, 60-second judge slide, demo GIF)
Changes since 86.9: CI now also clones fresh, installs, runs the one-command demo + report and the SLD domain end to end (green); README quickstart is 3 commands; no hardcoded paths outside the deck builder's template argument; VALIDATION.md has both domains in one table and states robust mode is default-off; deck gained a 60-second summary slide and real numbers on Brief/Opportunity; docs/img/pipeline_demo.gif made from real files (raw material for the video, not a video).

| | Own /10 | Working /25 | Accuracy /25 | Variation /20 | Originality /15 | Impact /15 | Jury total |
|---|---|---|---|---|---|---|---|
| Code | 8.8 | 18.7 | 13.0 | 16.4 | 7.7 | 1.0 | 56.8 |
| Docs | 8.5 | 3.5 | 8.2 | 2.1 | 5.6 | 5.3 | 24.7 |
| Deck (11 + 6 appendix slides) | 8.5 | 0.6 | 0.0 | 0.0 | 0.0 | 5.7 | 6.3 |
| **All** | | **22.8** | **21.2** | **18.5** | **13.3** | **12.0** | **87.8** |
| Target | 9+ | 24.4 | 24.8 | 19.5 | 15 | 15 | ~99 |
| Gap | | -1.6 | -3.6 | -1.0 | -1.7 | -3.0 | -11.2 |

Robust mode: partial 67-task table in VALIDATION.md (noise rows still arriving): it helps on gaussian noise (about 31 vs 19 tasks), hurts on 1-degree rotation and non-classic blur; still off by default, no Variation credit. The per-criterion table above lists what is missing and who can do it. All numbers are my estimates.

### SCORECARD 2026-12-04 (night): SLD v2 topologies, checker bug found by mutation, robust mode v3 (rows partly pending)
What changed since 87.8: samples/sld2 (458 tasks, 3-bus chain with two ties, bypass isolators): checker 458/458, mutation 953/953; the mutation run found a real checker bug (forced-open vs toggle) and a mutation-tool bug, both fixed; v1 SLD re-verified 506/506; robust verifier v3 fixes blur (plain 34 of 67, robust 56) and tilt regressions, still mixed (JPEG no gain, small rotation slightly worse, noise partly better; salt-and-pepper and scan rows pending). Not done: third domain (HVAC/fire-water), ring/cross-tie and parallel-train topologies.

| Criterion | Before (87.8 card) | Now | Target | Missing (kami) |
|---|---|---|---|---|
| Working /25 | 22.8 | 23.0 | 24.4 | video, strong-model run on both domains (needs key), Mohit's key decision |
| Accuracy /25 | 21.2 | 21.8 | 24.8 | human check + second annotator (Mohit), checker written by a different author, scan-robust reading not achieved |
| Variation /20 | 18.5 | 19.0 | 19.5 | third domain, ring/parallel-train topologies, robust rows still mixed |
| Originality /15 | 13.3 | 13.6 | 15 | full read of TopoPID-VQA appendices, PIDQA, ChatP&ID; no "first" claim possible |
| Impact /15 | 12.0 | 12.0 | 15 | video, a real user or reviewer, multi-model runs, public release |
| **Total /100** | 87.8 | **89.4** | ~99 | -9.6 |

Own score (/10): **Code 8.9** (SLD v2, CI incl. fresh clone, tests; held back by robust mode being mixed and a single-author key/checker), **Docs 8.6** (VALIDATION/SLD_DOMAIN/ORIGINALITY current and candid; no human-check table), **Deck 8.6** (17 slides, real numbers; not yet viewed in PowerPoint with the template fonts). None is 9+.

What is left in the sandbox for 9+ (all my estimates):
1. Third small domain (HVAC damper or fire-water) with generator + independent checker + mutation + twins, >= 200 tasks (+0.5 Variation, +0.3 Originality). Large: new renderer and checker.
2. More SLD topologies: ring/cross-tie, parallel trains, nested isolation (+0.3 Variation).
3. Finish the robustness run, then a stronger scan path (adaptive threshold, template matching of device symbols) for salt-and-pepper and scan; or write the negative result (+0.3 Accuracy at most).
4. A second, differently-built checker for one domain (template matching vs the current colour/net method) to cut the single-author risk (+0.5 Accuracy).
5. Refresh MODEL_EXPERIMENTS/README numbers once any model run exists (needs a key, so not from me).
Not reachable here: human check, video, key, user evidence, public release.

### History: video v3 scorecard (3:27, 9.2 / 10)
Demo video v3 (results/demo_video.mp4, 3:27, silent, recorded 2026-12-05, terminal font 34 px at 1080p, real commands and files, two long waits sped up 6x and labelled, no key or machine name on screen): my score 9.2 / 10 (v2 was 9.0; the 4:22 length and the unreadable small command are fixed). Held back from 9.5 by: no voice-over yet (Mohit records it, text and timings in docs/VOICEOVER.md), Docker is not shown (CI only), the README and validation pages are still small text when scrolled. I did not reach 9.5 and do not claim it.

How much the video shows for each jury criterion (my own /10, evidence on screen):

| Criterion | Video evidence | /10 |
|---|---|---|
| Working | repo, git log, a real generate run in the terminal, README quickstart, one-command card | 9.5 |
| Accuracy and validation | mutation sweep run live, checker B on the unseen seed (1053 / 1054) from VALIDATION.md, main checker 1051 / 1054 on the card | 9.5 |
| Meaningful variation | twin images page, legend-flip card, three palettes and 11 families on the card | 9.0 |
| Originality and engineering | deck slide 2 and appendix F (read prior work, not seen is not proven absent), two checkers | 8.5 |
| Practical impact and clarity | use and limit card, pending list stated, saved Gemini report with not recorded fields | 8.5 |
