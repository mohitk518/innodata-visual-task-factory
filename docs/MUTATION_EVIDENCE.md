# Mutation-testing evidence (pixel verifier)

Method (`tools/mutation_sweep.py`, seeds 1000-1059): edit the rendered PIXELS so the drawn topology changes, apply the same
change independently to the ground-truth graph, and require the pixel verifier's all-pairs reachability to match exactly.
`answers_changed` shows how many mutations actually changed some answer (the check is not vacuous).

| Mutation | applied | changed some answer | verifier tracked exactly |
|---|---|---|---|
| erase a pipe segment | 60 | 23 | 60 / 60 (after fix; 51 / 60 before) |
| paint an open valve closed | 60 | 29 | 60 / 60 |
| join a crossing (close gap + dot) | 56 | 10 | 56 / 56 |

## Failure found and fixed (documented manual fix)
The first sweep failed 9 of 60 erase-mutations (seeds 1002, 1010, 1011, 1014, 1023, 1028, 1038, 1042, 1057): the verifier
bridged ANY vertical gap shorter than 17 px, so a plain broken pipe looked like a drawn crossing and "connected". Fix
(`verify_raster._crossing_bridges`): bridge a vertical gap only where a horizontal stroke runs through it. Re-run:
176/176 tracked; 26 unit tests pass. The mutation sweep found a real bug that the 4-seed unit tests had missed.

Limits: three mutation types, 176 mutations, synthetic images only. Raw numbers: `results/v1/mutation_sweep.json`.
