# IsoFactory — a visual task factory for P&ID isolation reasoning

Innodata AI Hackathon 2026 · Track 2 (Visual Task Factory) · status: v0 prototype

IsoFactory procedurally generates piping diagrams (equipment, junctions, crossings, valves that are visibly open or
closed) and asks questions an isolation/lockout check depends on: *is there an open path between two units?*,
*what is connected to this tank?*, *if this valve were closed, would flow still reach…?*, *which single valve would
isolate these two units?* Answers come from the generator's graph and are independently re-derived from the
image pixels; each diagram also gets a **minimal-pair twin** that differs by one valve and has the opposite answer.

## Quick start
```bash
pip install pillow numpy scipy pytesseract pytest   # also needs the tesseract binary
python -m isofactory generate --out samples/v0 --n 40 --seed 1000
python -m pytest -q
```
Outputs: `images/*.png`, `plants/*.json` (ground-truth graphs), `tasks.jsonl` (prompt, gold answer, metadata),
`validation_report.json` (ground truth vs. pixel verifier agreement).

## Current evidence
226/226 tasks agree between ground truth and the independent pixel verifier (40 diagrams); 10 unit tests pass.
Model evaluation has not been run yet.

See `docs/` for requirements, architecture, originality research, risks and roadmap.
