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

## Palette sweeps (2026-12-04) — second and third visual style, same verifier
Command: `python tools/mutation_sweep.py --seeds 30 --seed0 5000 --palette <warm|blueprint>` (pixels edited in that palette's colours; verifier reads the edited image; answers compared with an independently mutated graph).
| palette | erase pipe | paint valve closed | join crossing |
|---|---|---|---|
| warm | 30/30 tracked (11 changed an answer) | 30/30 (8 changed) | 25/25 (4 changed) |
| blueprint | 30/30 (11) | 30/30 (8) | 25/25 (4) |
Classic palette (earlier, seeds 1000+): 176/176. Files: `results/v1/mutation_sweep_{warm,blueprint}.json`.
Bug found by the first warm sweep (seed 5002, 3 mutation types failed): the BASELINE already misread one equipment tag (P-309B read as P-308B) — a single-threshold OCR error, not a topology error. Fix: tag OCR now takes a majority over several scales/thresholds among well-formed tags. The same fix repaired the 4 disagreements on plant 02019 in samples/v2.
samples/v2 re-verified after the fix (`python tools/revalidate.py samples/v2`): **1131/1131** agree (all 11 families).

## Classic sweep re-run after OCR voting
Re-run on the final verifier: erase 60/60, close 60/60, join 56/56 (176/176). Raw: results/v1/mutation_sweep_classic_rerun.json.
