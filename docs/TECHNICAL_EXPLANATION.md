# IsoFactory — technical explanation (submission item 4)

## Problem and application
Before maintenance, a plant must be isolated (lockout/tagout, LOTO): the operator reads a piping diagram and decides whether
unit A can still exchange fluid with unit B, which valves would isolate them, and what happens if one valve changes state.
A wrong reading is a safety error, not a cosmetic one. IsoFactory tests whether multimodal models can make these judgements
from the *picture*: valve open/closed state, one-way check valves, and pipes that cross without connecting are drawn symbols
that the question text does not reveal.

## Design decisions
1. **Procedural generator, ground truth by construction.** `generator.py` builds a plant graph (equipment, junctions, pipes,
   gate/ball/check valves) with a seeded Dijkstra grid router; `render.py` draws it. Seeds make every dataset reproducible.
2. **Two semantics, deliberately different.** Directed *flow* (check valves pass one way only) versus LOTO *positive isolation*
   (a check valve never counts as isolation). Models that conflate them are caught and attributed (`reverses_check_valves`,
   `check_valve_counted_as_isolation`).
3. **Independent verification.** `verify_raster.py` re-derives every answer from pixels plus the question text only (morphological
   component analysis, OCR for tags, Hungarian assignment of valves to pipes). It never reads the generator graph.
   Agreement on the shipped sample is checked per task (`validation_report.json`).
4. **Minimal-pair twins.** Each diagram gets twins that differ in exactly one valve state or one check-valve direction so the
   answer flips. A model that ignores the image cannot score on pairs; we report pair accuracy and image-insensitivity.
5. **Balancing.** A dataset-level balancer equalises yes/no per family so always-yes / always-no baselines score ~0.5.
6. **Evaluation harness.** Provider adapters read keys from environment variables only; blind mode (no image), perturbations
   (downscale, JPEG), repeats and caching; Wilson confidence intervals; difficulty buckets; misreading attribution.

## Assumptions and limits (honest scope)
- Synthetic, clean, vector-style P&IDs — not scans of real drawings; no ISA-complete symbol set; one sheet per diagram.
- The verifier shares the *renderer's public legend* (colours, symbol geometry); it is independent of the generator's graph and
  of any evaluated model, but not of the drawing convention itself.
- Only valve/check/crossing reasoning is covered; no pumps, control loops or double block-and-bleed yet.
- No claim of being the first P&ID benchmark; closest prior work is stateless undirected-graph P&ID QA (see ORIGINALITY_RESEARCH.md).

## Reused components
Pillow, NumPy, SciPy (ndimage, linear_sum_assignment), pytesseract/Tesseract, pytest, DejaVu fonts. No external datasets, no
pretrained models in the pipeline itself.

## Variation strategy
Layout (grid size, equipment mix and counts), routing, valve kinds/states/orientations, check-valve directions, crossings vs
junctions, instrument distractors, question family and difficulty; plus single-symbol twins.

## Validation evidence
See README, `results/v1/validation_report.json`, `results/v1/mutation_sweep.json` (pixel-mutation sweep), `tests/`.
