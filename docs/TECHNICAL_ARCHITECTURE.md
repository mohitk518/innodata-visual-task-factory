# Technical architecture

```
generator.py ──Plant (graph + layout + style)──► render.py ──PNG──► verify_raster.py (pixels + legend + question text)
     │                                                                   │
     ▼                                                                   ▼
solver.py (flow + LOTO semantics) ──► questions.py (7 families, Balancer, minimal pairs) ──► pipeline.py ──► report
                                                                          │
                                          evaluate.py (model adapters, cache, blind, perturb) ──► analysis.py
```

| Module | Role |
|---|---|
| `spec.py` | Public legend: symbol geometry, colours, legend text given to models |
| `generator.py` | Seeded synthesis. Equipment types TK/P/C/E/R/D/F with rect/circle/capsule shapes and 2×2–3×2 sizes; junctions (degree ≥3); spanning tree + loops; Dijkstra router (perpendicular crossings only, per-plant crossing cost); gate/ball/check valves; instrument bubbles (distractors); per-plant style (cell 36–44 px, line 2–4 px, 2 fonts, tag schemes) |
| `render.py` | Pillow rasteriser; crossings = broken vertical line; junction = dot; equipment white-filled so port lines end at the outline; tags auto-fit; layouts with illegible tags are rejected |
| `solver.py` | `can_flow` (directed; closed valves block; check valves one-way), `isolated` (LOTO: only closed isolation valves count), cut sets, minimal-pair search |
| `questions.py` | Templates, `Balancer` (dataset-level answer balance), route difficulty metadata |
| `verify_raster.py` | Stroke decomposition (morphological opening), crossing-gap bridging that cannot bridge valve gaps, valve classification by profile asymmetry (check vs isolation), check direction from profile minimum, fill test for open/closed, OCR + optimal tag assignment, shape-generic equipment, **question parsing from text** |
| `evaluate.py` | Model adapters (keys from env only), sha256 cache, blind mode, perturbations (downscale50, jpeg40), repeats, baselines |
| `analysis.py` | Wilson CIs, balanced accuracy, minimal-pair accuracy and image-insensitivity, difficulty buckets, repeat agreement, misreading attribution |

Invariants under test: determinism (same process and across PYTHONHASHSEED); pipes share cells only at crossings;
twins differ in exactly one symbol; isolation implies no flow; verifier = ground truth on all pairs; verifier tracks
pixel mutations.
