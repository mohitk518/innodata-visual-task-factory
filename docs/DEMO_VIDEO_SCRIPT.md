# Walkthrough video — script and shot list (target 4:30, hard max 5:00)
Required by the organiser report: "a walkthrough video showing the pipeline running end to end". Record the real screen with a real narrator
(Mohit or a teammate). No AI avatar, no voice cloning. Windows: Win+G (Xbox Game Bar) -> Record, or Clipchamp screen recorder. 1080p, English,
upload as unlisted YouTube/Drive link ("anyone with the link"), paste the link in the form's Demo Video field.
Numbers marked [FILL] come only from files in the repo after the real model run. If the run is not done, say so on camera; never invent a number.

| # | Time | On screen | Narration |
|---|---|---|---|
| 1 | 0:00-0:25 | Title card, then `results/.../gallery.html` first pair | "Before a plant is serviced, an operator must isolate it: lock out the valves and check nothing can still flow. A misread diagram here is a safety incident, not a typo. Can multimodal models read these diagrams? IsoFactory is a factory that generates such diagrams, asks isolation questions, and checks every answer without trusting any model." |
| 2 | 0:25-1:05 | Terminal: `docker run --rm isofactory` (or `sh scripts/demo.sh`) running; show the three baseline lines and the report head | "One command runs the pipeline end to end, no API key: it generates diagrams, renders them, asks balanced questions, and verifies each answer twice - once from the plant graph that drew the picture, once from the pixels alone." |
| 3 | 1:05-1:50 | Gallery: a pair_state twin side by side | "Each diagram has a twin that differs by exactly one symbol - this valve is open, here it is closed. Same question, the answer flips. A model that ignores the picture cannot get both right." |
| 4 | 1:50-2:25 | Gallery: a legend-flip pair (identical image) | "Here the image is byte-identical. Only the legend changes: hollow now means CLOSED. The answer flips again. This separates reading the picture from reciting a convention." |
| 5 | 2:25-2:50 | Gallery: blueprint and warm palettes; open `docs` table of variation | "Three visual styles, locked valves, one-way check valves, crossings that do not connect, and double-block isolation. Every style is checked by the same pixel verifier." |
| 6 | 2:50-3:35 | `docs/MUTATION_EVIDENCE.md`, then terminal `python -m pytest -q` finishing green | "How do we know the verifier is not just echoing the generator? We edit the pixels - erase a pipe, paint a valve closed, join a crossing, add or remove a lock - and the answers must change exactly as an independently edited graph predicts. The first sweep failed nine of sixty; we found the bug, fixed it, and it now tracks every mutation. Current counts: classic 176 of 176, warm 85 of 85, blueprint 85 of 85; samples v2 agree 1131 of 1131." |
| 7 | 3:35-4:10 | `results/.../REPORT_*.md` (real run) | "Findings: a small free-tier model, gemini-3.5-flash-lite, scores 0.407 with the image, 0.472 blind and 0.483 for random guessing on 238 tasks - chance level; it answers the same way to both twins of a pair 90 to 100 percent of the time. With step-by-step reasoning it improves, and on a nine-task check a stronger model, gemini-3.5-flash, got 9 of 9, so the tasks are solvable from the image. Sample sizes are tiny; this is evidence the pipeline works, not a ranking. Perturbation runs are stress tests, not accuracy." |
| 8 | 4:10-4:30 | `docs/SELF_EVALUATION.md` limits list | "Limits, stated plainly: synthetic diagrams, three palettes, two domains, a small free-tier model run. What it gives you is a repeatable pipeline whose answers are independently checked. Thank you." |

## If the real model run is not finished at recording time
Replace shot 7 with: "The evaluation harness is ready and tested against a mock API; the real model results are being produced and will be added to the repository."
Do not show any made-up chart.
