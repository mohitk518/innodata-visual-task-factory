# Second domain: electrical single-line diagrams (SLD)

Same factory, different symbols and different semantics, to show the idea is not tied to P&IDs.

- **Diagram:** sources (circles) feed one or two busbars through breaker/isolator chains; loads hang off the buses; optional bus tie; one load may be dual-fed; every load has an earth switch. Blue squares = breakers, orange = isolators, green = earth switches; solid = CLOSED, hollow = OPEN (the legend can be flipped).
- **Semantics:** *energized* = a path of closed devices from a source. *Positively isolated* = every source-to-load connection contains an open ISOLATOR; open breakers do not count (the analogue of check valves). *Safe to work* = isolated AND earth switch closed.
- **Families (5) + twins (2):** energized, whatif (open one device), isolated, cutset (which single closed isolator would isolate the load), safe; pair_state (one device differs, answer flips), pair_legend (byte-identical image, flipped legend, answer flips).
- **Code:** `isofactory/sld.py` (generator, renderer, solver, task builder), `isofactory/verify_sld.py` (independent checker: PNG + question + public legend only; re-implements the semantics, does not import the solver), `tools/sld_build.py`, `tools/sld_verify.py`, `tools/sld_mutation.py`, `tests/test_sld.py`.
- **Sample:** `samples/sld` (40 plants, seeds 5000-5039).

## Results (all produced by the scripts above)
| check | result |
|---|---|
| tasks in samples/sld | 506 (energized 80, whatif 80, isolated 80, safe 80, cutset 38, pair_state 80, pair_legend 68) |
| independent verifier vs answer key | **506 / 506** (every family 100%) |
| mutation test (pixel edits, answers predicted from the semantic edit) | **1051 / 1051**: repaint 358/358, cut 339/339, short 354/354; 169 checks where the edit changed the answer, all tracked |
| legend-flip twins | same pixels asserted in tests/test_sld.py; 68 pairs in the sample |

## Profile v2: more topology families (samples/sld2)
`python tools/sld_build.py OUT 36 7000 v2` adds to the v1 families: a **3-bus chain with two bus ties** (A-B-C; 9 of 36 plants) and **bypass isolators** that run in parallel to a feeder's breaker chain (single-bus plants; 4 of 36), next to the v1 shapes (1 bus 5/36, 2 buses with tie and optional dual-fed load 22/36). Same five question families and twins.
| check | result |
|---|---|
| tasks | 458 (energized 72, whatif 72, isolated 72, safe 72, cutset 36, pair_state 72, pair_legend 62) |
| independent checker vs key | **458 / 458** (every family 100%; v1 sample re-verified 506/506 after the checker fix) |
| pixel-edit mutation tests | **953 / 953** (repaint 323, cut 308, short 322; 164 checks changed the answer) |
Not built: ring / cross-tie loops, parallel trains, nested isolation, a third domain (HVAC or fire-water).

### Two bugs found by the v2 mutation run (both fixed)
1. **Checker bug (real):** for "suppose device D is opened" the checker toggled D's drawn state, so a device already drawn open was treated as closed. The generator never asks about an open device, so no sample task was wrong, but the checker was. It now forces D open. Found by a `repaint` mutation that made D open.
2. **Mutation-tool bug:** erasing a shorted device's tag blanked a 80-pixel box, which also erased a neighbouring feeder's wire (an unintended cut). It now removes only the grey tag pixels. The first run (945/953) is kept in `results/v2/sld2_mutation_first_run_tool_bug.json`.

## Honest limits
- One simple topology family (2 buses at most, radial feeders, one optional dual-fed load); synthetic, clean rendering, one palette. The checker relies on the drawing conventions in the prompt (colours, circle = source, rectangle = load) and has no noise-robust mode.
- The harness's `pixel-verifier` baseline and the misreading-attribution analysis are written for the P&ID domain; for SLD tasks use `tools/sld_verify.py` (checker) and the generic `evaluate` runs. The answer key (solver) and checker were written by the same author, so shared misunderstandings of the semantics are possible; the human check form does not cover SLD yet.
- Balanced yes/no per family (see tasks); the `safe` family is ~60% "no".

## Profile v3: ring main (added 2026-12-04)

`generate(seed, profile="v3")` adds, to 3-bus plants (probability 0.8), a ring edge BUS-C to BUS-A drawn as a polyline around the diagram, with a breaker, an isolator-breaker pair and a breaker-isolator pair in series. Mutation uses a poly-segment cut.

| Check | Result |
|---|---|
| Pixel checker vs stored answers (`samples/sld3`, 30 plants) | 382 / 382 (energized 60, whatif 60, isolated 60, safe 60, cutset 28, pair_state 60, pair_legend 54) |
| Mutation (15 plants, 90 mutated images) | 788 / 788 checks, 127 of them changed the answer; no failures |

**Bug found by v3 and fixed:** the first run gave 379 / 382 and 777 / 788. A bypass isolator drawn beside a breaker had its tag crop run into the neighbour's box, so the checker read the neighbour's tag (duplicate tag CB-807) and returned no answer for 3 whatif tasks. Fix: the tag crop now stops at a neighbouring device's box on the same row. The first-run numbers are why the final ones can be trusted; v1 and v2 were re-verified after the fix: SLD v1 506 / 506, SLD v2 458 / 458, unchanged.
