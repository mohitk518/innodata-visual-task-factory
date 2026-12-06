# Submission text (form fields)

Counts are characters, measured with Python len(). Limit 1024 each. Every number is from this repo (see README and docs/VALIDATION.md). 

## Prototype Brief (1005 characters)

IsoFactory is a visual task factory for isolation (lock-out) reasoning. A seeded generator draws procedural diagrams in three domains: P&ID piping (11 question families, 3 palettes), electrical single-line diagrams and relay ladder logic. It asks yes/no and set questions where one symbol decides the answer: open or closed valve, check valve, crossing without junction, locked valve. Each diagram gets one-symbol twins and legend-flip twins (identical image, inverted legend). Every answer is re-derived from the pixels by an independent verifier: 1131 P&ID, 1346 single-line and 90 ladder tasks all match. A second P&ID checker agrees on 1604 of 1621 and, on two new seeds run once, 1053 of 1054 and 1074 of 1076 (main checker 1051 and 1076). Mutation tests (edit one symbol, the answer must follow) pass 176, 2792 and 1260 checks. Evaluation harness with blind mode; one small Gemini run: macro 0.407, blind 0.472. One person's check of 28 tasks: 10 matched (not a validation). Synthetic drawings only.

## Technology Stack (706 characters)

Python with Pillow and NumPy (rendering), SciPy (FFT template matching, assignment) and pytesseract/Tesseract OCR (tags) for the pixel verifiers; own graph solver. Seeded generator, three palettes, JSONL task packages with PNG images. Two independent P&ID checkers share only the public legend. Mutation-test and leakage-test tools, Wilson confidence intervals. Evaluation harness with SHA-256 response cache, blind and perturbation modes; Gemini API via environment variables only, no key stored. pytest (57 pass, 2 skipped), Docker image, GitHub Actions (Docker build, key-free demo, fresh-clone job). Self-contained HTML reports; deck built with python-pptx. One command, no API key: sh scripts/demo.sh.

## Demo video link field

https://drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view (1 min 20 s, Mohit's own voice and face; the link's sharing setting is Mohit's to check before submitting).

Rubric keywords covered: working prototype (one command, CI), accuracy and validation (independent verifiers, mutation tests), meaningful variation (palettes, twins, seeded), originality (legend-flip twins, two checkers, three domains), practical impact (isolation checks, model evaluation).
