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

## Honest limits
- One simple topology family (2 buses at most, radial feeders, one optional dual-fed load); synthetic, clean rendering, one palette. The checker relies on the drawing conventions in the prompt (colours, circle = source, rectangle = load) and has no noise-robust mode.
- The harness's `pixel-verifier` baseline and the misreading-attribution analysis are written for the P&ID domain; for SLD tasks use `tools/sld_verify.py` (checker) and the generic `evaluate` runs. The answer key (solver) and checker were written by the same author, so shared misunderstandings of the semantics are possible; the human check form does not cover SLD yet.
- Balanced yes/no per family (see tasks); the `safe` family is ~60% "no".
