# Submission text (form fields)

Counts are characters, measured with Python len(). Limit 1024 each. Every number is from this repo (see README and docs/VALIDATION.md). Pending items are named as pending.

## Prototype Brief (988 characters)

IsoFactory is a visual task factory for isolation (lock-out) reasoning. A seeded generator draws procedural diagrams in three domains: P&ID piping (11 question families, 3 palettes), electrical single-line diagrams and relay ladder logic. It asks yes/no and set questions where one symbol decides the answer: open or closed valve, check valve, crossing without junction, locked valve. Each diagram gets one-symbol twins and legend-flip twins (identical image, inverted legend). Every answer is re-derived from the pixels by an independent verifier: 1131 P&ID, 1346 single-line and 90 ladder tasks all match; a second P&ID checker agrees on 1270 of 1270, 1604 of 1621, and 1053 of 1054 on a new seed run once. Mutation tests (edit one symbol, the answer must follow) pass 176, 2792 and 1260 checks. An evaluation harness runs any model, with blind mode and perturbations; one small Gemini run is reported (macro 0.407, blind 0.472). Pending: human check, multi-model runs. Synthetic drawings only.

## Technology Stack (706 characters)

Python with Pillow and NumPy (rendering), SciPy (FFT template matching, assignment) and pytesseract/Tesseract OCR (tags) for the pixel verifiers; own graph solver. Seeded generator, three palettes, JSONL task packages with PNG images. Two independent P&ID checkers share only the public legend. Mutation-test and leakage-test tools, Wilson confidence intervals. Evaluation harness with SHA-256 response cache, blind and perturbation modes; Gemini API via environment variables only, no key stored. pytest (57 pass, 2 skipped), Docker image, GitHub Actions (Docker build, key-free demo, fresh-clone job). Self-contained HTML reports; deck built with python-pptx. One command, no API key: sh scripts/demo.sh.

Rubric keywords covered: working prototype (one command, CI), accuracy and validation (independent verifiers, mutation tests), meaningful variation (palettes, twins, seeded), originality (legend-flip twins, two checkers, three domains), practical impact (isolation checks, model evaluation).
