# Technical architecture

```
generator.py  ──Plant (graph + grid layout)──►  render.py ──PNG──►  verify_raster.py (pixels + legend only)
      │                                                                     │
      ▼                                                                     ▼
solver.py (ground truth from graph)  ──►  questions.py  ──tasks──►  pipeline.py: compare answers, report
                                                                          │
                                                       scoring.py ◄── model replies (evaluator: TODO)
```

| Module | Role |
|---|---|
| `spec.py` | The public drawing standard: sizes, colours, symbol meaning, legend text given to models |
| `generator.py` | Seeded plant synthesis: equipment placement, junctions (degree ≥ 3), spanning tree + loops, Dijkstra router on a cell grid with perpendicular crossings only, valve placement and states |
| `render.py` | Pillow rasteriser. Crossing = vertical line broken around horizontal; junction = filled dot; valve = red bow-tie (solid = closed). Tags placed only on blank space, ≥ 8 px apart, else the layout is rejected and regenerated |
| `solver.py` | Reachability, component, hypothetical closure, single-valve cut sets, minimal-pair search |
| `questions.py` | Five families and difficulty metadata (route length, crossings on route) |
| `verify_raster.py` | Independent parser: stroke decomposition (morphological opening), crossing-gap bridging that cannot bridge valve gaps, red-component valves with interior-fill state test, OCR (Tesseract) of tags, optimal tag→valve assignment |
| `scoring.py` | Strict JSON parsing; exact match; Jaccard reported for set answers |
| `pipeline.py` / `__main__.py` | CLI: generate → render → tasks → twins → verification report |

Key invariants (tested): pipes share cells only at crossings; each crossing has exactly two pipes; isolation valves
are open and sufficient; twins differ in exactly one valve; generation and rendering are deterministic per seed.

Planned: `evaluate.py` (model adapters behind env-var API keys, caching, retries), blind text-only baseline,
analysis notebook producing accuracy by family × difficulty factor.
