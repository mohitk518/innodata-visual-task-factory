# Track 2 (Visual Task Factory): requirement -> where it is in this project

**Sources actually held (nothing below is from memory):**
- S1 `docs/REQUIREMENTS.md`: Track 2 problem statement as PARAPHRASED R1-R6, from https://hack2skill.com/event/innodata, public page, verified 2026-11-13 23:40 IST. The verbatim wording is stored below ('Official Track 2 text', read by Mohit 2026-12-04); this paraphrase predates it; the early snapshot files were removed from the repository before submission. My own re-fetch on 2026-12-04 returned only an empty JavaScript shell; the verbatim text comes from Mohit's reading of the page.
- S2 snapshots `2026-11-14_dashboard.json` (submission form fields) and `2026-12-03_event_dashboard.json`.
- S3 organiser e-mail clarifications of 2026-11-14 (Hack2skill support), recorded in S1.
- S5 **Official page read live by Mohit in Chrome, 2026-12-04 20:58 IST** (https://hack2skill.com/event/innodata), relayed to me in chat, not fetched by me (my own fetch returned an empty shell). It states: Team Size 1-4, "solo or teams of up to 4"; event-page deadline 6 December 2026 11:59 PM IST (the dashboard says 11:55 PM, which we use). Track 2 text as relayed: pipeline for synthetic images and visual questions with verified answers, plus a testing framework showing strengths and weaknesses of multimodal AI. Submit: working solution, source code, setup instructions, sample outputs, validation evidence, brief technical explanation. This confirms R1-R6 and C1-C4 in substance; verbatim wording is now stored in the section 'Official Track 2 text' below.
- S4 organiser deck template "Innodata | IDEA SUBMISSION" (uploaded file) and the user's list of its 11 slide headings.

| # | Requirement (source) | Where in the project | Status | Notes |
|---|---|---|---|---|
| R1 | Choose an image family and a visual-understanding problem with practical impact (S1) | P&ID isolation / LOTO (docs/USE_CASES.md, deck slides 2-3); second family: electrical single-line (docs/SLD_DOMAIN.md, deck App. D) | done | no real-plant evidence; synthetic only |
| R2 | Automated pipeline: synthetic images, questions, verifiable reference answers (S1) | `python -m isofactory generate`, isofactory/{generator,render,questions,solver}.py, tools/sld_build.py, `sh scripts/demo.sh`; CI green | done | |
| R3 | Explain application, why errors matter, how synthetic examples represent the visual challenges (S1) | docs/TECHNICAL_EXPLANATION.md, docs/USE_CASES.md, deck slides 2-4 | done | claims limited to synthetic drawings |
| R4 | Every task needs visual understanding; image has sufficient evidence (S1) | state/legend-flip twins; text-only leakage test (0 of 11 families above null); blind baseline in docs/MODEL_EXPERIMENTS.md | partly | the real blind run (0.472) was not below the image run (0.407): reported, not hidden |
| R5 | Reliable checking; reference answers validated independently of the evaluated model (S1) | solver + pixel checker A: 1131/1131 (P&ID), 506/506 + 458/458 (SLD); mutation 176/176, 1051/1051, 953/953; strict JSON scoring; docs/VALIDATION.md | partly | human check of 28 tasks pending (Mohit); checker B (second implementation) running; checkers and keys share one author |
| R6 | Evaluate frontier multimodal models; investigate strengths and weaknesses (S1) | scripts/run_eval.sh, docs/MODEL_EXPERIMENTS.md, results/v2/REPORT_*.md | half | one small model (Gemini flash-lite, 238 tasks), a few think/strong-model subsets; no multi-model frontier comparison (no quota/key) |
| E1 | Implementation 25%: runs end to end, reusable beyond one example (S1/S2) | as R2; Docker + fresh-clone CI | done | |
| E2 | Validity 25%: visual dependence, sufficient evidence, independent verification (S1/S2) | as R4, R5 | partly | |
| E3 | Variation 20%: vary visual relationships / reasoning (S1/S2) | 11 P&ID families, 3 palettes, SLD v1-v3 topologies, twins | done (more possible) | robust-to-scan reading is mixed, not a requirement |
| E4 | Originality 15%: design choices, scope, resources, honest limitations, quality of findings (S1/S2) | docs/ORIGINALITY_RESEARCH.md, VALIDATION.md limits, SELF_EVALUATION.md | partly | TopoPID-VQA read only in part |
| E5 | Impact 15%: application, why errors matter, scoring separates right from wrong, demo clarity (S1/S2) | docs/USE_CASES.md, deck slide 10, docs/img/pipeline_demo.gif | partly | no video yet; no real user |
| C1 | Runnable code with setup/run instructions (S1) | README quick start (3 commands), Dockerfile | done | |
| C2 | Sample outputs judges can inspect (S1) | samples/v1, v2, sld, sld2 (sld3 in progress), results/ | done | |
| C3 | Validation evidence: tests and results (S1) | tests/ (pytest, CI), docs/VALIDATION.md, MUTATION_EVIDENCE.md | done | |
| C4 | Technical explanation incl. reused components, manual steps, limitations (S1) | docs/TECHNICAL_EXPLANATION.md | done | refresh when checker B and SLD v3 are final |
| C5 | Demo where scoring separates right from wrong (S1) | `sh scripts/demo.sh` (always-yes 0.38 vs pixel-verifier 1.0), pipeline_demo.gif | half | demo VIDEO not made (planned for tomorrow) |
| C6 | No API keys or secrets in the submission (S1) | docs/SECURITY_AUDIT.md; key only via env var | done | the Gemini key was pasted in chat once; rotate it |
| F1 | Form: prototype brief <= 1024 chars (S2) | docs/SUBMISSION_TEXT.md | done | counted with len(): 1005 and 706 characters |
| F2 | Form: technology stack <= 1024 chars (S2) | docs/SUBMISSION_TEXT.md | done | 706 characters |
| F3 | Form: GitHub PUBLIC repository link (S2) | repo mohitk518/innodata-visual-task-factory | to confirm | an unauthenticated clone worked on 2026-12-04, so it is currently readable by anyone; Mohit decides if that is intended |
| F4 | Form: demo video link (S2) | none | nahi | tomorrow, with Mohit |
| F5 | Form: solution deck PDF <= 5 MB (S2) | deck/IsoFactory_Innodata_IDEA_SUBMISSION.pdf, ~1.07 MB, 17 pages | done | |
| T1 | Team size 1-4: "solo or teams of up to 4" (S5) | solo team "IsoFactory" (leader Mohit Katara) | done | solo is allowed; my earlier "3-4 members, solo not accepted" note (from the 2026-11-13 paraphrase) was wrong and is withdrawn |
| T2 | Deadline: **6 December 2026, 11:55 PM IST** on the Participant Dashboard (recorded 2026-11-14, confirmed by Mohit 2026-12-05); the event page text read on 2026-12-04 says 11:59 PM IST | n/a | open | the two sources differ by 4 minutes; **plan for 11:55 PM**, the earlier one. My earlier edit of this doc to 11:59 was wrong and is reverted |
| X1 | Own API keys / free tiers / open-source models allowed; document every model/library/tool (S3) | docs/MODEL_EXPERIMENTS.md, TECHNICAL_EXPLANATION.md | done | |
| X2 | 100-200 tasks per model is acceptable (S3) | 238 tasks on flash-lite, subsets elsewhere | done | |
| X3 | Template deck, 11 slides (S4) | deck (11 main + 6 appendix) | done | exact 11th heading unconfirmed |

## Official Track 2 text (verbatim, as read by Mohit on the event page)

**Source: event page https://hack2skill.com/event/innodata, read 2026-12-04 (Chrome, by Mohit; pasted into the chat and copied here as given. I did not fetch it myself: my own fetch returned an empty page shell).**

> AI models can describe pictures, read charts, and answer visual questions — but how accurately do they understand what they're seeing? Create a system that generates visual tasks and uses independently verified answers to evaluate AI models.

**What You'll Build**
- A pipeline that generates synthetic images and visual questions.
- Verified answers to evaluate model responses.
- A testing framework that reveals where multimodal AI succeeds or struggles.

**Submit:** "Submit a working AI solution for your chosen challenge, along with source code, setup instructions, sample outputs, validation evidence, and a brief technical explanation via your Participant Dashboard."

**Criteria:** Working Implementation 25 %, Accuracy & Validation 25 %, Meaningful Variation 20 %, Originality & Engineering 15 %, Practical Impact & Clarity 15 %.

**Team size:** 1-4. **Deadline:** 6 Dec 2026, 11:59 PM IST as read on the event page; the Participant Dashboard says 11:55 PM IST. Use 11:55 PM.

### Where each official line lives in the project
| Official line | Project location | Status |
|---|---|---|
| Pipeline that generates synthetic images and visual questions | `python -m isofactory generate`, `isofactory/{generator,render,questions}.py`, `tools/sld_build.py` | done |
| Verified answers to evaluate model responses | graph solver + pixel checker (`verify_raster.py`, `verify_sld.py`), second checker `verify_b.py`; docs/VALIDATION.md | done; human check pending |
| Testing framework that reveals where multimodal AI succeeds or struggles | `isofactory/evaluate.py`, report with twins and misreading attribution; docs/MODEL_EXPERIMENTS.md | done; one small-model run only |
| Source code | GitHub repo | done |
| Setup instructions | README (3 commands), Dockerfile | done |
| Sample outputs | samples/v1, v2, sld, sld2, sld3; results/ | done |
| Validation evidence | docs/VALIDATION.md, MUTATION_EVIDENCE.md, tests, CI | done |
| Brief technical explanation | docs/TECHNICAL_EXPLANATION.md | done |
| Participant Dashboard submission, deck, video | deck PDF done; final video (1 min 20 s, Mohit's voice and face) linked in README and docs/SUBMISSION_TEXT.md; final submit pending (Mohit) | open |

**Outside the problem statement?** Nothing we built contradicts it. Additions beyond what it asks: a second image family (single-line diagrams), the optional robust reader, mutation tests, Docker/CI. They do not replace any requirement; the main story is P&ID, with single-line diagrams as evidence of reuse.

**Project problem statement ke andar hai: haan**, because R1-R6 are each addressed (R1-R3 done, R4-R6 partly or half). The gaps that remain are evidence gaps (human check, multi-model runs, video), verbatim-text storage (the team-size rule is not a risk: solo is allowed), not scope problems.
