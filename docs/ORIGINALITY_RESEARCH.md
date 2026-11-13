# Originality research

Status: first scan, 2026-11-13 (web search, ~6 queries). A deeper literature review was attempted but did
not run (usage limit) — **re-run before finalising originality claims.** No global uniqueness is claimed.

## Existing work and what it already covers
| Area | Examples | Ground truth | Gap relative to our concept |
|---|---|---|---|
| Low-level geometric primitives | BlindTest "VLMs are blind" (arXiv 2407.06581): line intersections, overlapping circles, path counting | Procedural | Abstract shapes; no application semantics; no state (valves) or counterfactuals |
| Synthetic reasoning environments | Sphinx (arXiv 2511.20814, 25 task types); VBVR-Pro (300 procedural tasks, verifiable scorers); EasyARC | Procedural | Broad puzzle suites; not an engineering-document domain |
| Non-local tracing | "VLMs have Tunnel Vision" (arXiv 2507.13361) incl. Circuit Connections; TraversalBench; line-tracing study (arXiv 2605.15672) | Procedural | Tracing a single wire; no valve state, isolation or cut-set reasoning |
| Instrument reading | MeasureBench (CVPR 2026), ClockBench, gauge papers | Real + synthetic | Crowded area — **avoided** |
| Schematics / circuits | V2G-Audit (arXiv 2602.11678), DiagramNet (arXiv 2605.01338), AMSBench, Netlistify | Mixed | Electrical; mostly parse-to-graph methods, not a generated eval factory with state |
| P&ID question answering | PIDQA (MAKE 7(2):39, 64k QA on 500 real sheets); ChatP&ID GraphRAG (AIChE J., arXiv 2603.22528); "Grounded and Faithful P&ID Reasoning" (NeurIPS 2026) | Real sheets / DEXPI | Closest prior work. Uses real diagrams and recovered graphs; aims to make models answer; not a procedural factory with minimal-pair counterfactuals and independent pixel verification |
| Floor plans / maps | FloorplanQA/PlanQA, MapTrace, floor-plan parsing | Synthetic/structured | Considered as concept C |

## Three concepts considered
**A. IsoFactory — P&ID isolation tasks (SELECTED).** Procedural piping diagrams with equipment, junctions, crossings
(broken line = no connection), valves with visible open/closed state. Questions: reachability, component
enumeration, hypothetical valve closure, single-valve isolation cut sets, and minimal-pair twins (one valve flipped
→ answer flips). Answers from the generator graph and independently re-derived from pixels.
*Why it matters:* lockout/tagout isolation decisions depend on exactly these readings; a wrong "isolated" call
can expose workers to live process fluid. *Overlap risk:* medium (P&ID QA papers above, tracing benchmarks).

**B. Control-room instrument panels.** Gauges, dials, indicator lamps. *Rejected:* MeasureBench/ClockBench already
cover this well; lower originality.

**C. Floor-plan egress under hazards.** Rooms, doors (open/locked), fire zones; "safe route from X to exit?".
*Kept as fallback / possible second image family* to prove the pipeline generalises. Overlap with FloorplanQA/MapTrace.

## Differentiators we can defend (each must be backed by evidence before claiming)
1. **State-dependent topology:** the same drawing yields different answers depending on small visual states (valve fill).
2. **Minimal-pair twins:** images that differ by a single valve symbol with opposite answers — a direct test that the
   model used the image rather than priors. Pair accuracy (both twins right) is reported separately.
3. **Two independent answer derivations:** generator graph vs. a pixel parser that only knows the published legend.
4. **Reasoning variation, not count:** trace / enumerate / counterfactual / cut-set families on identical evidence.
5. **Deterministic scoring:** strict JSON, exact match, no LLM judge.

## Open originality risks
- The NeurIPS 2026 P&ID paper may include a synthetic benchmark — read the full paper (TODO).
- Line-tracing-with-crossings overlaps BlindTest/TraversalBench; our framing must emphasise state + isolation semantics.
