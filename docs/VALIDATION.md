# Validation evidence — in one place (updated 2026-12-04)
Every number below comes from a file in this repo; the command or file is given next to it. Nothing here is a human-validation result yet.

## 1. Solver vs independent pixel verifier
The reference answer comes from the graph solver. A second answer is re-derived by `isofactory/verify_raster.py` from **the PNG, the question text and the public drawing legend only** (never the graph, metadata or gold answer). Agreement is recorded per task.
| Set | Tasks | Agree | Where |
|---|---|---|---|
| samples/v1 (classic profile) | 740 | **740 / 740** | `samples/v1/validation_report.json` |
| samples/v2 (11 families, 3 palettes) | 1131 | **1131 / 1131** (re-verified 2026-12-04 with `python tools/revalidate.py samples/v2`) | `samples/v2/validation_report.json` |
History: the first v2 generation had 4 disagreements, all on one warm-palette diagram (OCR read `P-309B` as `P-308B`); fixed by OCR voting, then re-verified (see section 2).

## 2. Mutation testing (is the verifier tracking the picture, or echoing the generator?)
Pixels are edited so the drawn topology changes; the same change is applied independently to a copy of the graph; the verifier's all-pairs reachability must match. `docs/MUTATION_EVIDENCE.md` has the method and the bug history.
| Palette | erase pipe | paint valve closed | join crossing | Total tracked |
|---|---|---|---|---|
| classic (seeds 1000–1059) | 60/60 | 60/60 | 56/56 | **176/176** |
| warm (seeds 5000–5029) | 30/30 | 30/30 | 25/25 | **85/85** |
| blueprint (seeds 5000–5029) | 30/30 | 30/30 | 25/25 | **85/85** |
Non-vacuous: mutations changed an answer in 23 / 29 / 10 of the classic cases (erase / close / join) and 11 / 8 / 4 in each new palette. Bugs the sweeps found and we fixed: the verifier bridged any vertical gap (9/60 failures first), and an OCR single-threshold misread (warm). The classic sweep was re-run after the OCR-voting change: erase 60/60, close 60/60, join 56/56 (176/176 verifier flips as predicted; results/v1/mutation_sweep_classic_rerun.json).
Also tested: lock add/remove pixel mutations, brute-force check of the double-block solver, cross-process determinism (`pytest`: 57 passed, 2 skipped).

## 3. Twins (the answer must depend on the picture)
`pair_state`, `pair_check`, `pair_dbb`: images differ in exactly one symbol and the answer flips. `pair_legend`: the image is byte-identical and only the legend text changes (hollow = CLOSED), so the answer flips. In samples/v2: 190 + 104 + 90 + 176 = 560 pair tasks (twin answers always one yes and one no).

## 4. Text-only baseline (leakage)
Two tests, both grouped cross-validation by diagram against a permutation null (200 permutations).
- **Question text only** (`--no-meta`; tags reduced to their type prefix): **0 of 11 families above the null** (e.g. whatif 0.516 vs null 0.634, flow 0.54, isolated 0.477, twin families 0.50). `results/v2/leakage_baseline_text_only.json`.
- **Question text plus plant-structure counts** (number of valves, equipment, crossings: an upper-bound probe, because a blind model is not given these numbers): 10 of 11 families not above the null; **whatif is marginally above it, 0.634 vs 0.624 (n = 93)**. So in whatif the answer correlates weakly with plant size, not with anything in the question wording. `results/v2/leakage_baseline.json`. With 11 families tested, one marginal exceedance is also what chance alone produces roughly 4 times in 10 (1 - 0.95^11).
- Cross-check with a real model: given the question without the image (blind), gemini-3.5-flash-lite scored 0.50 on whatif (n = 18, weak evidence) and 0.472 over all 238 tasks, about the random baseline 0.483 (`docs/BENCHMARK_RESULTS.md`).

## 5. Perturbation robustness (stress test only)
The verifier is valid on lossless PNG. On 134 tasks: clean 134/134, JPEG quality 40 or half-size 60/134 (`results/v1/verifier_robustness.json`). Perturbed model runs are stress tests, not accuracy.

## 6. Human check — NOT DONE YET
Kit: `human_check_v2.html` (28 tasks, at least 2 per family). Scoring: `python tools/human_check.py score samples/v2/tasks.jsonl human_answers.json`.
| Annotator | Tasks answered | Agreement with reference | Disagreements and cause |
|---|---|---|---|
| Mohit | [to be filled — not yet answered] | [to be filled] | [to be filled] |
| second person (optional) | [to be filled] | [to be filled] | [to be filled] |
No agreement figure may be quoted anywhere until this table is filled from the scorer's output.

## 7. Known limits
Renderer and verifier share one public drawing standard (`spec.py`); only a human check can test that standard itself. Synthetic diagrams, two domains (P&ID, single-line), three palettes. Verifier not robust to JPEG or scaling.

## Robustness to scan-like degradations (small sample, honest)
Sample: first 2 plants of samples/v2 = 21 tasks (tools/verifier_robustness2.py; raw: results/v2/verifier_robustness2.json). Clean images: 67/67 plain and robust on a 6-plant sample. "plain" = default verifier, "robust" = optional `robust=True` (3x3 median + palette snap for geometry, OCR from original pixels).

| degradation | plain | robust |
|---|---|---|
| gaussian noise sigma 12 | 21/21 | 21/21 |
| gaussian noise sigma 25 | 10/21 | 15/21 |
| blur 1.0 px | 11/21 | 10/21 |
| JPEG q75 | 15/21 | 21/21 |
| JPEG q40 | 10/21 | 12/21 |
| rotation 1 deg | 21/21 | 16/21 |
| rotation 2 deg | 19/21 | 21/21 |
| salt-and-pepper 1% | 10/21 | 10/21 |
| combined scan (rot+noise+blur+JPEG75) | 10/21 | 9/21 |

Reading: the verifier is exact on clean renders, tolerates mild noise, and the robust mode helps on JPEG and strong noise. It is NOT a scan-grade reader: blur, salt-and-pepper and the combined scan fail about half the tasks, and robust mode is worse on rot1 (16 vs 21) and slightly worse on blur and scan. Small n (21 tasks, 2 plants), one noise seed, no CIs; rotation only small angles, no rescaling. Dataset answer keys come from the solver, which does not depend on this; the verifier is for clean task images. Robust mode is off by default.

## Robustness, larger sample (67 tasks, 6 plants, 3 palettes) — PARTIAL, run still going
Tool: tools/verifier_robustness2.py (raw: results/v2/verifier_robustness3.json). Robust mode now = deskew + conservative despeckle + (noise-gated) median + unsharp only if the image is detected as blurred; text is read from the prepared pixels plus a denoised copy as extra OCR votes. Changes since the 21-task table above: the first version of the new preprocessing broke clean images (37/67) and was fixed (page-colour-relative ink detection; sharpening only when blur is detected).

| degradation | plain | robust | note |
|---|---|---|---|
| none (clean) | 67/67 | 67/67 | no harm on clean images |
| blur 1.0 px | 34/67 | 30/67 | robust is WORSE overall here; on classic-palette images alone it fixed blur (12/12 on 2 images), so the sharpening/detector does not carry over to the blueprint and warm palettes |
| JPEG q40 | 30/67 | 30/67 | no change |
| rotation 1 deg | 65/67 | 41/67 | robust is clearly WORSE: the deskew step hurts for small angles that plain mode already tolerates; to fix: skip deskew below ~1.5 deg |
| gaussian noise 25, seed 0 / seed 1 | 20/67, 18/67 | 31/67, 32/67 | robust helps here (about +11 to +14 tasks); seed 2 not run |
| salt-and-pepper 1% (seeds 0/1/2) | 32 / 30 / 36 of 67 | **57 / 56 / 61 of 67** | gain on all 3 seeds; raw: results/v2/verifier_robustness5.json |
| combined scan: rotation + noise + blur + JPEG q75 (seeds 0/1/2) | 33 / 24 / 25 of 67 | 30 / 30 / 29 of 67 | mixed: worse on seed 0, better on 1 and 2; far below clean either way |

Reading: the optional robust mode currently helps only in narrow cases and hurts on small rotations and non-classic blur; it stays OFF by default and is not a claim of scan-grade reading. Pending rows will be added when the run finishes; no number here is estimated.

## Both domains at a glance (agreement and mutation)
| domain | tasks | independent pixel checker = answer key | pixel-edit mutation tests |
|---|---|---|---|
| P&ID (samples/v2, 11 families, 3 palettes) | 1131 | 1131/1131 | classic 176/176, warm 85/85, blueprint 85/85 |
| Electrical single-line v1 (samples/sld, 5 families + 2 twin types) | 506 | 506/506 (re-verified after the checker fix) | 1051/1051 (repaint 358, cut 339, short 354; 169 checks changed the answer) |
| Electrical single-line v2 (samples/sld2: 3-bus chain with two ties, bypass isolators) | 458 | 458/458 | 953/953 (repaint 323, cut 308, short 322; 164 changed the answer); the first run was 945/953 and exposed a real checker bug and a mutation-tool bug, both fixed (docs/SLD_DOMAIN.md) |
| Electrical single-line v3 (samples/sld3: ring main, polyline geometry) | 382 | 382/382 (first run 379/382, tag-crop bug fixed) | 788 / 788 (repaint, cut, short; 127 changed the answer) |
| **Single-line total** | **1346** | **1346/1346** | **2792/2792** (1051 + 953 + 788) |
Sources: results/v2/*, results/v1/mutation_sweep_*.json, samples/sld/validation_report.json, results/v2/sld_mutation.json; reproduce with scripts/verify_all.sh and tools/sld_verify.py / tools/sld_mutation.py. The checker and the key were written by the same author (shared misreading of the rules is possible); the human check (28 P&ID tasks) is still to be done and does not cover SLD.

## Default behaviour of the robust mode
`robust=False` is the default everywhere (verify_all.sh, evaluate, demo, CI); the numbers in the tables above for clean images are from the default mode. Robust mode is opt-in, and per the tables it hurts on small rotations and non-classic blur, so it is documented as experimental, not as a feature of the answer key.

Example of the degradations (same crop, plant 02002): ![degraded](img/example_degraded.png)

## Robustness, final configuration ("v3": gated sharpening/median, no deskew below 1.5 degrees) — rows that have finished
67 tasks, 6 plants, 3 palettes. Raw: results/v2/verifier_robustness4.json and verifier_robustness4b.json (all rows below are finished; nothing is estimated). Earlier configuration (table above) is kept for the record: it was worse on blur and 1-degree rotation.

| degradation | plain | robust v3 | note |
|---|---|---|---|
| none (clean) | 67/67 | 67/67 | no harm |
| blur 1.0 px | 34/67 | **56/67** | fixed by detecting blur and sharpening; was 30/67 before |
| JPEG q40 | 30/67 | 30/67 | no gain |
| rotation 1 deg | 65/67 | 62/67 | slightly worse than plain (was 41/67 before) |
| gaussian noise 25, seed 0 | 20/67 | **31/67** | gain; seeds 1 and 2 were not run in this final configuration |
| salt-and-pepper 1% (seeds 0/1/2) | 32 / 30 / 36 of 67 | **57 / 56 / 61 of 67** | gain on all 3 seeds; raw: results/v2/verifier_robustness5.json |
| combined scan: rotation + noise + blur + JPEG q75 (seeds 0/1/2) | 33 / 24 / 25 of 67 | 30 / 30 / 29 of 67 | mixed: worse on seed 0, better on 1 and 2; far below clean either way |

All rows are now finished (results/v2/verifier_robustness5.json). Robust v3 helps on blur, gaussian noise and salt-and-pepper, is mixed on the combined scan (24-33 plain, 29-30 robust of 67), ties on JPEG, and is a little worse than plain on small rotation. Even where it helps it is far from clean accuracy (56/67 on blur, 31/67 on noise). It stays default-off; the answer key never depends on it.

## Second independent P&ID checker (checker B), 2026-12-04

`isofactory/verify_b.py` re-reads the PNG with no code from the main pixel checker (A): nearest-palette-colour classes, valve detection by FFT template matching, pipe nets from connected components plus a crossing-bridge rule, its own BFS / Dijkstra semantics. It shares only `spec.py` (the public legend). Run: `tools/checker_b_agree.py samples/v2` over all 1131 tasks (292 image/palette pairs).

| Pair | Agree | Rate |
|---|---|---|
| A vs stored answers | 1131 / 1131 | 100 % |
| B vs stored answers | 1084 / 1131 | 95.8 % |
| A vs B | 1084 / 1131 | 95.8 % |

**All 47 disagreements are errors of B, not of A** (every one has A == stored answer). They fall on 19 of 100 plants: reach_set 6, isolate_set 8, isolate_ops 3, pair_state 8, pair_legend 6, pair_dbb 5, pair_check 3, isolated 3, whatif 3, flow 1, double_block 1. Valve tags and open/closed/locked states were read correctly in the plant inspected (02004); what B gets wrong is net connectivity (reach sets too small, isolate sets too large).

**Likely cause (correlation, not proven):** 18 of the 19 bad plants contain two crossings on neighbouring grid cells, against 1 of 36 plants without adjacent crossings; 18 of 64 plants with adjacent crossings fail. B's crossing-bridge rule (pipe | gap | thin run | gap | pipe) is tuned for single crossings. B was not fixed after this run; the number above is the honest first result. Consequence: B is evidence that the stored answers are reproducible by a second reader on 95.8 % of tasks and that the 4.2 % gap is B's weakness; it is not yet a second 100 % verifier. Same author for both checkers.

### Checker B after one fix (same day)

Diagnosis on plant 02004 (net-label overlay): the crossing-bridge rule skipped a crossing when the crossed pipe was already in the same net as one side (a loop through a junction). The rule required three distinct nets; it now requires only that the two vertical pieces are not yet joined. This was the single change (the earlier guess about short pieces between neighbouring crossings was tried first and changed nothing; reverted). Correlation with adjacent crossings in the first run was real, because adjacent crossings often sit on loops.

| Pair | First run | After fix |
|---|---|---|
| B vs stored answers | 1084 / 1131 (95.8 %) | **1121 / 1131 (99.1 %)** |
| A vs B | 1084 / 1131 | 1121 / 1131 |
| A vs stored answers | 1131 / 1131 | 1131 / 1131 |

The 10 remaining disagreements are all errors of B (A matches the stored answer each time), on 6 plants (first-run file kept as `results/v2/checker_b_agreement_first_run.json`):
- **OCR failures, 7 tasks:** plant 02038 (3), 02067 (3), 02068 (1): B logged "equipment OCR failed" or "valve tag OCR failed" and returned no answer or a wrong set.
- **Connectivity or probing, 2 tasks:** 02017-04 isolate_set and 02066-05 isolate_ops return a different valve set; cause not investigated.
- **Comparison artefact, 1 task:** 02010-04 has the same valves as the stored answer but in a different order; as sets it agrees (1122 / 1131 set-level; the strict figure above is what the script reports).

B is not tuned further. It reproduces 99.1 % of stored answers from a separate implementation; both checkers share one author and the public legend.

### Checker B, second fix: tag assignment (same day)

Plant 02017: B had swapped the tags of two neighbouring valves (HV-104, HV-109), so the lock square landed on the wrong one. Cause: greedy nearest-label matching, while the renderer can place a label nearer the neighbouring valve. Fix: one global assignment (Hungarian, scipy) of tag words to valves, distance <= 70 px. Full 1131 rerun (`results/v2/checker_b_agreement.json`; the run before this fix is kept as `checker_b_agreement_after_bridge_fix.json`):

| Pair | Bridge fix only | + tag assignment |
|---|---|---|
| B vs stored answers | 1121 / 1131 | **1122 / 1131 (99.2 %)** |
| A vs B | 1121 / 1131 | 1122 / 1131 |

Remaining 9, all errors of B (A is right each time): OCR failures of equipment or valve tags 7 (plants 02038 x3, 02067 x3, 02068 x1); 02066-05 where B does not detect one open ball valve (XV-6; 11 of 12 valves found), so its valve list lacks it, cause of the miss not investigated; 02010-04 has the right valves in a different order (set-equal, so 1123 / 1131 as sets). No further tuning: honest number stays 1122 / 1131.

### Checker B, third round: 1131 / 1131 (2026-12-05), with a caveat

Two more fixes, both in B's reading of text and tags:
1. **Hyphenless OCR repair.** Tesseract often drops the thin hyphen and confuses the suffix letter (`P-129B` read as `P1296`; `P-181A` as `PI81A`). B now repairs a reading using only the public tag format (prefix-NNN, pumps may end in A/B; valves XV/HV/NRV/V-N). This fixed the 7 OCR cases (plants 02038, 02067, 02068).
2. **Duplicate tags.** In plant 02066 two valves were both read as `XV-4` (`XV-6` was misread). When two words get the same tag, B re-reads both with every OCR variant and assigns distinct tags by vote (assignment problem). This fixed the missed open ball valve.
3. **Comparison rule.** The agreement script compares set answers as sets (the questions say "List every ..."); raw list-equality gives 1129, the two others differ only in order (02010-04 and one more).

| Pair | After tag assignment | Now |
|---|---|---|
| B vs stored answers | 1122 / 1131 | **1131 / 1131** (set comparison; 1129 with strict list order) |
| A vs B | 1122 / 1131 | 1131 / 1131 |

**Caveat, stated plainly:** B was debugged on exactly these 1131 tasks, using the mismatches as feedback. 1131 / 1131 is therefore not a held-out agreement figure. It shows that a second reader, after repair, reproduces every stored answer; it does not show that B would score 100 % on a new sample. **Held-out check, done afterwards:** a fresh set (`python -m isofactory generate --out DIR --n 25 --seed 91000 --profile v2 --no-verify`, 25 plants, 270 tasks), B run once with no further change: **270 / 270** against the stored answers (main checker A also 270 / 270; `results/v2/checker_b_heldout.json`). That is a small sample (25 plants), so it supports, but does not prove, that B generalises; larger held-out sets would narrow it. Run files: `results/v2/checker_b_agreement.json` (final), `..._after_tag_assignment.json`, `..._after_bridge_fix.json`, `..._first_run.json`.

## Third domain: relay ladder logic (2026-12-05)

`isofactory/ladder.py` (generator, renderer, solver), `isofactory/verify_ladder.py` (independent pixel checker), `tools/ladder_{build,verify,mutation}.py`, `samples/ladder` (10 plants, 90 tasks), `docs/LADDER_DOMAIN.md`.

| Check | Result |
|---|---|
| Pixel checker vs stored answers | **90 / 90** (energized 20, whatif 20, flipset 10, pair_state 20, pair_legend 20) |
| Mutation: repaint input, erase/add slash, short a contact, cut a coil wire (120 mutated images) | **1260 / 1260**; 192 checks changed the answer, all predicted by the solver |
| Tests | `tests/test_ladder.py`, 3 tests |

Found during development, fixed before the numbers above (first run 53/54, mutation 1583/1584): (a) the generator could create inputs that no contact shows, so a question about them was unanswerable from the image; inputs are now only those drawn; (b) a wire painted across a contact split its bars in the colour mask and the checker lost the input square; the checker now bridges that gap.

### Checker B on a larger held-out set (2026-12-05)

Generated with `python -m isofactory generate --out DIR --n 120 --seed 95000 --profile v2 --no-verify` (120 fresh plants, seeds never used for tuning), B run once with no change: **1270 / 1270** tasks agree with the stored answers, and the main checker A also 1270 / 1270 (`results/v2/checker_b_heldout_120.json`). Together with the earlier 25-plant run (270 / 270) that is 1540 held-out tasks, no disagreement. Limits: same generator and public legend as the tuning set, so this shows B generalises to new random plants of this drawing style, not to other drawing styles or real scans; same author for both checkers.


## Checker B on 150 more fresh plants (seed 97000), 2026-12-05
Generated with `python -m isofactory generate --out DIR --n 150 --seed 97000 --profile v2 --no-verify`; B run once, no change after seeing the result (results/v2/checker_b_heldout_150.json). **B vs stored answers: 1604 / 1621 (98.9 %)**; main checker A vs stored answers: 1621 / 1621; A vs B: 1604 / 1621. All 17 disagreements are errors of B (A equals the stored answer), spread over 5 plants and 9 families (reach_set 3, isolate_set 2, whatif 2, pair_dbb 2, double_block 2, pair_state 2, pair_legend 2, isolated 1, flow 1). I have not diagnosed them; B was not changed, so this stays a held-out figure. The earlier 120-plant run (1270 / 1270, seed 95000) and 25-plant run (270 / 270) used different seeds; each figure stands on its own, and the honest summary is that B is very close to A but not perfect on fresh plants (17 misses in 1621 here).


## Checker B: diagnosis of its misses on a separate new set (seed 98000, 100 plants), 2026-12-05
This set was generated only to diagnose; the held-out figures above (1604 / 1621 and the older ones) were **not** re-run and **not** tuned. B changed nothing here. Result: B vs stored answers **1010 / 1020 (99.0 %)**, main checker A 1020 / 1020, A vs B 1010 / 1020 (results/v2/checker_b_diagnosis_100.json). The 10 misses fall on 7 plants and are by family: isolate_set 4, reach_set 2, whatif 2, isolate_ops 2.

Cause, from comparing B's detected valves with the plant files: **all 10 are tag-reading errors, none is a topology or valve-state error.**
- Tag not read (3 plants: 98004, 98069, 98072): B finds the valve symbol but returns no tag for XV-6 and XV-8 (XV-6 in two plants, XV-8 in two; all other valves of those plants were read). The valve then cannot be named, so isolate_set / isolate_ops answers lose it (answers become shorter, empty, or whatif flips to "none").
- Digit confusion or extra character (3 plants: 98034, 98061, 98095): D-394 read as D-334, P-354A as P-334A, HV-15 as HV-115.
So the remaining B errors are text-reading (small-digit OCR on 6, 8, 9, 5, 3 at this tag size), which is a weakness of reading text from pixels, not of the graph logic. A fix (for example reading digit templates for these glyphs) has not been made. If one is made, it must be tested on a new unseen set, and the 1604 / 1621 figure stays as the record of the version that produced it.



## Checker A: tag-reading fix and a second unseen test (seed 101000), 2026-12-05

Why: on the unseen seed 99000 checker A had 3 misses, all tag-reading errors (V-104 read as W-104, XV-12 as XV-120, one what-if flipped). On the tuning seed 98000 the new tool `tools/checker_a_tags.py` (parsed valve and equipment tags against the plant file, one row per image) found 7 of 263 images with a wrong tag set, from two plants: V-13 read as V-131 (a pipe fragment inside the tag box) and as W-13 (a speck and a cut glyph).

Fix (made on seed 98000 only): `_strip_strays` in isofactory/verify_raster.py keeps only pixels within 2 px of the tag's ink mask and drops thin slivers on the box edge, before the existing OCR voting. A first version that also dropped small components removed the hyphen and broke two other plants (98032, 98067); that was caught on the same tuning set and replaced by the version above. Nothing else in A changed.

- **Tuning set (seed 98000, 100 plants, 263 images):** tag sets exactly right 256 / 263 before (results/v2/checker_a_tags_tuning_98000_before.json), **263 / 263** after (..._after.json). This is a tuning result, not a test.
- **New unseen set (seed 101000, 100 plants, 272 images, 1076 tasks), run once after the code was committed, no change afterwards:** tag sets exactly right **272 / 272** (results/v2/checker_a_tags_unseen_101000.json); checker A vs stored answers **1076 / 1076** (results/v2/checker_a_unseen_101000.json). Seed 101000 had not been used anywhere before (earlier seeds: 91000, 95000, 97000, 98000, 99000).
- **Kept as they were:** A 1051 / 1054 on seed 99000 (before the fix), B 1053 / 1054 on seed 99000, B 1604 / 1621 and 1010 / 1020 and 1018 / 1020 (see above). Checker B on seed 101000 is in the next bullet.
- **Checker B on the same unseen seed 101000 (1076 tasks), run once, B's code not changed since seed 99000:** B vs stored answers **1074 / 1076 (99.8 %)** (results/v2/checker_b_unseen_101000.json). Both misses are tag-reading errors in B, in isolate_set: 101061-04 (a valve tag was not read, so V-4 was missing from the answer) and 101089-04 (V-14 read as V-4). Checker A agrees with the stored answers on all 1076 here. B's OCR was not touched in this round; this is its second unseen-seed run (99000: 1053 / 1054).
- **Reading this honestly:** one clean run of 1076 tasks does not prove A is always right on new seeds; with a 95 % Wilson interval the true agreement is at least about 99.6 %. The pytest suite (57 passed, 2 skipped) passed after the change.

## Checker B fix, tuning set vs unseen test set, 2026-12-05
**Fix (made on the tuning set only):** `_read` in isofactory/verify_b.py now collects readings from 10 OCR variants (5 with the character whitelist, 5 without) and takes the most frequent valid reading. Cause found on seed 98000: Tesseract with the whitelist returned nothing for some 6 and 8 glyphs, and the old first-match rule could pick a wrong digit.
- **Tuning set (seed 98000, 100 plants, 1020 tasks):** B vs stored answers 1010 -> **1018 / 1020** after the fix (results/v2/checker_b_tuning_98000_after_fix.json). The 2 left are one equipment tag misread (P-354A as P-334A). I stopped there. This number is not a test result because the set was used to find the bug.
- **Unseen test set (seed 99000, 100 plants, 1054 tasks), run once, no change afterwards:** **B vs stored answers 1053 / 1054 (99.9 %)**; main checker A vs stored answers **1051 / 1054 (99.7 %)** (results/v2/checker_b_unseen_99000.json). B's one miss: 99039-03 isolate_set returned no valve (tag V-104 not read). A's three misses are tag-reading errors in A, not topology: 99022-02 whatif (flipped yes), 99022-04 isolate_set (XV-120 for XV-12), 99039-03 isolate_set (W-104 for V-104).
- **Kept as they were:** 1604 / 1621 (seed 97000, held-out) and 1010 / 1020 (seed 98000, before the fix) were produced by the earlier version and are not re-run.
- **Reading:** on shipped samples A equals the key by construction of development; on a fresh seed A is not perfect either (99.7 %), and the same kind of error (small-glyph tag OCR) is the weak point of both checkers. The old claim "pixel verifier = key" holds for the shipped samples, not as a guarantee for every new seed; the generator's own answer key is the ground truth, and the checkers estimate how reliably it can be read from pixels.

## Human check of 28 tasks (one person, small sample)

Mohit Katara answered the 28 tasks of `human_check_v2.html` by looking at the picture and legend only. **10 of 28 matched the stored answer (36 %)**; a 95 % Wilson interval is about 20 % to 55 %. This is one person, 28 tasks, no repeat and no second rater. It is **not** a validation of the answer key and is not used as one: the keys are derived and cross-checked by the pixel checkers (sections above). We have not reviewed the 18 disagreements one by one, so we do not know how many came from hard-to-read drawings, time pressure or misreading, and we do not claim a reason. The score is reported as given by Mohit; his answer file is not stored in this repository.
