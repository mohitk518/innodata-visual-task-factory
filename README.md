# IsoFactory — a visual task factory for P&ID isolation reasoning

Innodata AI Hackathon 2026 · Track 2 (Visual Task Factory) · status: v2 prototype

**Who uses it, and why**
- *Plant-safety and LOTO teams:* a practice and screening set that checks whether a reader of drawings (person or model) tells open from closed, check valves from isolation, crossings from junctions.
- *Model-evaluation teams:* verified answers (solver and pixel verifier agree), twin pairs that expose answers not tied to the picture, a leakage test and a key-free harness.
- *Benchmark builders:* a seeded factory with two domains (P&ID, electrical single-line) and mutation tests to reuse for their own diagram tasks.
- Not a plant-safety tool: synthetic drawings only, no certified procedure.

## In 30 seconds
**What it is.** A factory that draws piping diagrams (P&ID style), asks the questions a lock-out / isolation check depends on, and checks every answer *from the pixels*, not only from the generator.
**Why it matters.** Before maintenance, someone must show that equipment is isolated. One symbol decides it: a hollow or solid valve, a one-way check valve, a line that crosses another without connecting. We test whether models read those symbols.
**How to run it** (no API key, about 2 minutes): `pip install -r requirements.txt` (plus the `tesseract-ocr` binary), then `sh scripts/demo.sh`.

| Diagram | Same diagram, one valve changed |
|---|---|
| ![example plant](docs/img/example_plant.png) | ![twin](docs/img/example_twin.png) |
| Q: *With every valve in the position shown, can fluid flow from C-337 to D-380?* **Verified answer: yes** | Same question. **Verified answer: no** |

"Verified" = the graph solver and an independent pixel verifier (sees only the PNG and the question text) give the same answer. One-command self-check (exits non-zero on any failure, ~5 min): `sh scripts/verify_all.sh`. Who uses it and how: [docs/USE_CASES.md](docs/USE_CASES.md). Evidence in one place: [docs/VALIDATION.md](docs/VALIDATION.md). Model runs: [docs/MODEL_EXPERIMENTS.md](docs/MODEL_EXPERIMENTS.md). Honest self-rating and gaps: [docs/SELF_EVALUATION.md](docs/SELF_EVALUATION.md).

IsoFactory procedurally generates piping diagrams (equipment, junctions, pipes that cross without connecting,
isolation valves that are visibly open or closed, one-way check valves, instrument distractors) and asks the questions a
lockout/tagout (LOTO) isolation check depends on. Every answer is computed from the generator's graph **and
independently re-derived from the image pixels and the question text**; each diagram also gets **single-symbol
minimal-pair twins** (one valve's state or one check valve's direction changed → the answer flips).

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

## Quick start (3 commands, no API key)
```bash
git clone https://github.com/mohitk518/innodata-visual-task-factory && cd innodata-visual-task-factory
pip install -r requirements.txt           # plus the tesseract binary (apt install tesseract-ocr)
sh scripts/demo.sh                        # generate -> pixel-verify -> baselines -> report (about 2 minutes)
```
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

## Second domain
Electrical single-line diagrams (breakers, isolators, earth switches; `docs/SLD_DOMAIN.md`): `python tools/sld_build.py OUT 40 5000 && python tools/sld_verify.py OUT` (506 tasks, checker 506/506, mutation 1051/1051).

## Validation at a glance

| What | Result | Where |
|---|---|---|
| Main pixel checker vs stored answers, P&ID | 1131 / 1131 (v2), 740 / 740 (v1) | docs/VALIDATION.md |
| Main pixel checker, single-line diagrams | v1 506 / 506, v2 458 / 458, v3 (ring) 382 / 382 | docs/SLD_DOMAIN.md |
| Checker B (second, independent P&ID reader, own code, shares only the public legend) | 1121 / 1131 on the last full run (99.1 %); all misses are B's own errors; rerun after a tag-assignment fix is noted in VALIDATION.md | docs/VALIDATION.md |
| Mutation tests (edit one symbol, the answer must follow) | P&ID 176 / 176; SLD v1 1051 / 1051, v2 953 / 953, v3 788 / 788 | docs/MUTATION_EVIDENCE.md, results/v2/ |
| Robustness to scans (optional robust mode, default off) | clean images exact; blur, salt-and-pepper, full scan are only partly recovered | docs/VALIDATION.md, section on robustness |

**Pending, not done:** human check of 28 tasks (by a person, not by us); multi-model evaluation (one small model run only, 238 tasks); demo video. Both checkers and the generator share one author and one public legend, so these numbers show consistency, not independence from our own drawing standard.

## Evidence so far (v2 profile, samples/v2)
- 100 diagrams, 292 images, 1131 tasks, 11 families — **1131/1131** agree with the independent pixel verifier (`samples/v2/validation_report.json`).
- Text-only classifier on question text does not beat a permutation null in any family (`results/v2/leakage_baseline.json`).
- Always-yes / always-no / random baselines: 533 / 536 / 533 of 1131 correct (≈0.47-0.47-0.47).

## Evidence for the v1 profile (samples/v1)
- samples/v1: 100 diagrams, 232 images, 740 tasks — **740/740** agree with the independent pixel verifier.
- yes/no families balanced (always-yes scores 0.50 on each); always-yes gets 0.0 minimal-pair accuracy.
- 26 tests incl. pixel-mutation tests (erase a pipe / paint a valve closed / join a crossing → verifier follows).
- Mutation sweep: 176/176 pixel mutations tracked exactly (it first found and fixed a real verifier bug, 9/60 erase failures) — `docs/MUTATION_EVIDENCE.md`.
- **Frontier-model results: none yet** — blocked on API access. Nothing is estimated.

See `docs/` (requirements, architecture, originality research, risks, roadmap, decision log).
