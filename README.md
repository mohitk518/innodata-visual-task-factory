# IsoFactory: a visual task factory for isolation reasoning on diagrams

Innodata AI Hackathon 2026 · Track 2 (Visual Task Factory) · team IsoFactory (Mohit Katara, Naman Singh Kushwaha)

**What it is.** A factory that draws piping diagrams (P&ID style), electrical single-line diagrams and relay ladder logic, asks the questions a lock-out / isolation check depends on, and checks every answer *from the pixels*, not only from the generator. Each diagram gets one-symbol twins (flip one valve, the answer flips) and legend-flip twins (identical image, inverted legend).

**What is new / Kya naya hai.**
1. **Legend-flip twins:** two tasks use a byte-identical image and only the legend is inverted, so the answer flips; a model that guesses from the picture alone gets exactly one of the two wrong.
2. **Mutation testing of the checkers:** edit one symbol in the drawing, the pixel checker's answer must follow (P&ID 176, single-line 2792, ladder 1260 checks, all followed).
3. **Two independent checkers** for P&ID: checker B is separate code that shares only the public legend (fresh plants: 1270 / 1270 on 120, 1604 / 1621 on 150 more). Limit: same author, same public legend.

**Real model run, as saved** (screenshots of [results/gemini_report.html](results/gemini_report.html); 12 curated examples plus all 238 tasks; fields the run did not save say "not recorded"):

| Summary | One wrong answer, with prompt, raw reply, expected answer |
|---|---|
| ![summary](results/screenshots/00_summary.png) | ![example](results/screenshots/01_example.png) |

**Run it** (no API key, about 2 minutes):
```bash
git clone https://github.com/mohitk518/innodata-visual-task-factory && cd innodata-visual-task-factory
python3 -m venv .venv && . .venv/bin/activate     # Python 3.10 or newer
pip install -r requirements.txt           # plus the tesseract binary (apt install tesseract-ocr)
sh scripts/demo.sh                        # generate -> pixel-verify -> baselines -> report
```
These exact steps were run on a fresh clone on 2026-12-06 (Python 3.13, new venv): `pytest` 57 passed, 2 skipped; `demo.sh` 25 of 25 agree; `verify_all.sh` 67 of 67 agree. The scripts are `sh` scripts: on Windows use WSL or Git Bash. The Docker route is below (CI builds it on every push).

**Submitted deck:** [deck/IsoFactory_Innodata_IDEA_SUBMISSION.pdf](deck/IsoFactory_Innodata_IDEA_SUBMISSION.pdf) (11 slides, the organiser's template order). Extra proof pages are kept apart in [deck/Appendix_evidence.pdf](deck/Appendix_evidence.pdf).

**Demo video (1 min 20 s, recorded by Mohit with his own voice and face):** [https://drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view](https://drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view)

**60-second quickstart** (real output of `sh scripts/demo.sh`, 2026-12-05; about 1 min 45 s on a 2-core cloud machine, no key):
```
$ sh scripts/demo.sh
  "n_tasks": 25,  "n_images": 8,  "agree": 25,
baseline:always-yes: 10/25 correct
baseline:random: 9/25 correct
baseline:pixel-verifier: 25/25 correct
demo report: /tmp/isofactory_demo/REPORT.md
```
Exact numbers of the random baseline can differ by run settings; the generator is seeded, the baselines are not a model result.

**Proved so far:** an independent pixel checker agrees with every stored answer (1131 P&ID + 1346 single-line + 90 ladder-logic tasks); mutation tests confirm the checker follows single-symbol edits; a second, separately written P&ID checker agrees on 1131 / 1131 (tuned on its own misses) and 1270 / 1270 on 120 fresh plants. **Fresh-clone check (2026-12-05):** `pytest` 57 passed, 2 skipped; GitHub Actions Docker build + key-free run + pytest green on main (the Docker daemon is not available in my workspace, so the Docker run is evidenced by CI only).

**Model runs (gemini-3.5-flash-lite only; the larger flash model hit its free quota):** P&ID macro 0.407 (blind 0.472), ladder 0.444 (blind 0.500, random 0.444), single-line subset 0.511 (blind 0.553, random 0.596): all near chance ([details](docs/MODEL_EXPERIMENTS.md)).

**Fresh seed (99000, 1054 tasks, run once):** second checker B 1053 correct, main checker A 1051 (3 tag-reading misses), see docs/VALIDATION.md.
**Second fresh seed (101000, 1076 tasks, run once, after the tag-reading fix of checker A):** main checker A 1076 correct, tag sets 272 / 272 images; the fix was made on seed 98000 only, see docs/VALIDATION.md. Checker B on the same seed: 1074 of 1076 (two tag-reading misses in B).

**Not done:** multi-model evaluation (one small model only; the larger flash model hit its free quota). One person's human check of 28 tasks was done (10 matched the stored answer; small sample, not a validation claim, see docs/VALIDATION.md). Details in the table below.

| Diagram | Same diagram, one valve changed |
|---|---|
| ![example plant](docs/img/example_plant.png) | ![twin](docs/img/example_twin.png) |
| Q: *With every valve in the position shown, can fluid flow from C-337 to D-380?* **Verified answer: yes** | Same question. **Verified answer: no** |

"Verified" = the graph solver and an independent pixel verifier (sees only the PNG and the question text) give the same answer. Self-check (exits non-zero on failure, ~5 min): `sh scripts/verify_all.sh`. More: [validation](docs/VALIDATION.md) · [model runs](docs/MODEL_EXPERIMENTS.md) · [use cases](docs/USE_CASES.md) · [prior work](docs/PRIOR_WORK.md) · [throughput and cost](docs/THROUGHPUT.md) · [extra evidence pages (10 pages)](deck/Appendix_evidence.pdf) · [full 21-page deck](deck/IsoFactory_full_version_21_pages.pdf) · [technical risks and limits](docs/TECHNICAL_RISKS.md) · [real Gemini run, 12 examples + all 238 (open in browser)](results/gemini_report.html).

**Why it matters.** Before maintenance, someone must show that equipment is isolated. One symbol decides it: a hollow or solid valve, a one-way check valve, a line that crosses another without connecting. We test whether models, and people, read those symbols. Not a plant-safety tool: synthetic drawings only, no certified procedure.

## What IsoFactory does differently

| | TopoPID-VQA and PIDQA (read in full text: TopoPID-VQA except two appendices; PIDQA main text) | IsoFactory |
|---|---|---|
| Questions on valve open/closed state, check valves, locks, double block | none among TopoPID-VQA's 28 families; none in PIDQA | yes (11 P&ID families) |
| Where the answer key comes from | one oracle / annotation graph | solver, plus independent pixel checkers that re-derive it |
| Tests of the checker itself | not seen | mutation tests: 176 + 2792 + 1260 |
| Controls inside the data | chance floors, leakage checklist (TopoPID-VQA) | twins, legend-flip twins, blind run, leakage test |
| Drawings | synthetic (Digitize-PID, 500 sheets) | synthetic, seeded, unlimited, 3 palettes |
| Domains | P&ID | P&ID, single-line, relay ladder |
| Where they are ahead | 3,000 / 64,000 questions, denser sheets, a trained method with results, graph recovery scores | none: IsoFactory is a benchmark, not a method |

"Not seen" means not found in what I read, not proven absent. No "first" claim. Details: [docs/PRIOR_WORK.md](docs/PRIOR_WORK.md). **Who uses it:** model-evaluation teams, safety/engineering teams checking an AI assistant, dataset builders ([docs/USE_CASES.md](docs/USE_CASES.md); no adopters yet).

## Validation at a glance

| What | Result | Where |
|---|---|---|
| Main pixel checker vs stored answers, P&ID | 1131 / 1131 (v2), 740 / 740 (v1) | docs/VALIDATION.md |
| Main pixel checker, single-line diagrams | 506 + 458 + 382 = 1346 / 1346 (v1 single bus, v2 bus chain, v3 ring) | docs/SLD_DOMAIN.md |
| Third domain: relay ladder logic (Boolean reasoning) | 90 / 90 tasks; mutation 1260 / 1260 | docs/LADDER_DOMAIN.md |
| Checker B (second, independent P&ID reader, own code, shares only the public legend) | 1131 / 1131 after two rounds of fixes on its own misses (so not held-out); **1270 / 1270 on 120 fresh plants, 270 / 270 on 25 earlier ones, but 1604 / 1621 on 150 further fresh plants (17 misses, all B's)**, each run once without changes | docs/VALIDATION.md |
| Mutation tests (edit one symbol, the answer must follow) | P&ID 176 / 176; SLD 1051 + 953 + 788 = 2792 / 2792; ladder 1260 / 1260 | docs/MUTATION_EVIDENCE.md, results/v2/ |
| Robustness (optional robust mode, default off; 67 tasks) | clean 67/67 both; blur 34 -> 56, Gaussian noise (1 seed) 20 -> 31, JPEG q40 30 -> 30, rotation 1 deg 65 -> 62 (slightly worse); salt-and-pepper (3 seeds) 30-36 -> 56-61 of 67; combined scan (3 seeds) 24-33 -> 29-30 of 67, mixed | docs/VALIDATION.md |

**Not done:** multi-model evaluation (flash-lite only; 238 P&ID, 90 ladder, 47 single-line tasks). The human check of 28 tasks was one person only, 10 of 28 matched the stored answer; it is a small sample and not used as validation. Both checkers and the generator share one author and one public legend, so these numbers show consistency, not independence from our own drawing standard.

## Models and tools used
- **Claude (Anthropic)** was the coding assistant for this repository: it wrote and ran most of the code, tests, documents and the deck under Mohit Katara's direction.
- **Gemini 3.5 flash-lite** (Google) is the evaluated model in the saved runs (P&ID, ladder, single-line subset). A larger Gemini flash model was tried but hit the free-tier quota and no result from it is reported.
- Open tools: Python, Pillow, NumPy, SciPy, pytesseract/Tesseract OCR, pytest, Docker, GitHub Actions, python-pptx, LibreOffice (deck PDF).
- **Demo video:** recorded by Mohit (screen, his own voice and face) and lightly edited. It is not AI-generated and has no cloned voice.

## Question families
| Family | Reasoning | Answer |
|---|---|---|
| flow | directed trace: valve states, check-valve direction, crossings vs junctions | yes/no |
| reach_set | exhaustive directed search from a unit | set |
| whatif | counterfactual valve closure, then trace | yes/no |
| isolated | LOTO judgement — check valves do **not** count as isolation | yes/no |
| isolate_set | cut sets: which single open valves would isolate two units | set |
| pair_state / pair_check | minimal pairs; scored per pair | yes/no ×2 |
| **v2 profile** (`generate --profile v2`) | | |
| double_block | does EVERY connection contain ≥2 closed isolation valves in series? (min-cost path; check valves do not count) | yes/no |
| isolate_ops | cut-set question where valves with an orange **lock square** must not be operated (the lock changes the answer) | set |
| pair_dbb | minimal pair: one valve toggled flips the double-block answer | yes/no ×2 |
| pair_legend | **legend-flip twin: byte-identical image, legend text inverted (hollow = CLOSED)**; answer flips — tests reading the legend, not a memorised convention | yes/no ×2 |

## More commands
More: `python -m pytest -q` (tests); `python -m isofactory generate --out samples/v1 --n 100 --seed 1000` (a bigger set).
# evaluate (keys from env vars only; never commit keys)
export ANTHROPIC_API_KEY=...              # or OPENAI_API_KEY / GEMINI_API_KEY
python -m isofactory evaluate --tasks samples/v1/tasks.jsonl --model anthropic:<model> --out results/v1/<name>
python -m isofactory evaluate ... --blind                 # text-only shortcut check
python -m isofactory evaluate ... --perturb jpeg40        # robustness
python -m isofactory evaluate ... --temperature 0.7 --repeats 3   # reproducibility
python -m isofactory report --tasks samples/v1/tasks.jsonl results/v1/* --md results/v1/REPORT.md
```
Baselines without network: `baseline:always-yes | always-no | random | pixel-verifier`.

## Docker
```bash
docker build -t isofactory .
docker run --rm isofactory                              # key-free demo: generate, verify, baselines, report
docker run --rm isofactory python -m pytest -q          # tests
```
CI (`.github/workflows/docker.yml`) runs the build, the demo (network off, no keys) and pytest on every push.

## More domains
- **Electrical single-line diagrams** (breakers, isolators, earth switches; [docs/SLD_DOMAIN.md](docs/SLD_DOMAIN.md)): `python tools/sld_build.py OUT 40 5000 && python tools/sld_verify.py OUT` (three profiles: 1346 tasks, checker 1346/1346, mutation 2792/2792).
- **Relay ladder logic** (Boolean reasoning: a slash means normally closed or normally open depending on the legend; [docs/LADDER_DOMAIN.md](docs/LADDER_DOMAIN.md)): `python tools/ladder_build.py OUT 10 7000 && python tools/ladder_verify.py OUT` (90 tasks, checker 90/90, mutation 1260/1260; small, no model run yet).

![ladder example](docs/img/example_ladder.png)
*Q: With every input as shown, is coil Y9 energized? One slash flips a contact; the legend decides what a slash means.*

## Evidence so far (v2 profile, samples/v2)
- 100 diagrams, 292 images, 1131 tasks, 11 families — **1131/1131** agree with the independent pixel verifier (`samples/v2/validation_report.json`).
- Text-only classifier on question text does not beat a permutation null in any family (`results/v2/leakage_baseline.json`).
- Always-yes / always-no / random baselines: 533 / 536 / 533 of 1131 correct (≈0.47-0.47-0.47).

## Evidence for the v1 profile (samples/v1)
- samples/v1: 100 diagrams, 232 images, 740 tasks — **740/740** agree with the independent pixel verifier.
- yes/no families balanced (always-yes scores 0.50 on each); always-yes gets 0.0 minimal-pair accuracy.
- 57 tests pass, 2 skipped, incl. pixel-mutation tests (erase a pipe / paint a valve closed / join a crossing → verifier follows).
- Mutation sweep: 176/176 pixel mutations tracked exactly (it first found and fixed a real verifier bug, 9/60 erase failures) — `docs/MUTATION_EVIDENCE.md`.
- **Frontier-model results: none yet** — blocked on API access. Nothing is estimated.

See `docs/` (requirements, architecture, originality research, risks, roadmap, decision log).
