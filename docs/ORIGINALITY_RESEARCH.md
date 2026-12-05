# Originality research

Last updated: 2026-11-14. Method: targeted web search + reading primary pages (~15 queries/fetches).
The automated deep-research run was attempted twice and did not start (account usage limit) — **re-run it before
final submission.** No global uniqueness is claimed anywhere in this project; claims below are "not found in the
sources reviewed".

## 1. Closest prior work (P&ID question answering)

| Work | What it does | Images to model? | Valve state / isolation / counterfactual / minimal pairs | Source |
|---|---|---|---|---|
| **PIDQA** (MAKE 7(2):39, 2025) | 64,000 QA pairs over the 500 synthetic sheets of Dataset-P&ID; 4 categories (simple counting, spatial counting, spatial connections, value-based rules). Answers via Cypher queries over a graph recovered by YOLOv11 + OCR + Hough. | **No** — only gpt-3.5-turbo translating text to Cypher; BLIP/GIT mentioned, not evaluated | Valve state not tested; isolation not explicitly tested; counterfactuals not tested; crossings treated as graph nodes (flagged as a risk), no QA category on them; no flow direction (edges bidirectional) | https://mdpi.com/2504-4990/7/2/39 |
| **Grounded and Faithful P&ID Reasoning** (NeurIPS 2026 workshop poster; Gadekar, Sakhinana, Runkana) | TopoPID-VQA, 3,000 topology questions; graph-grounded harness with 7 read-only operators | Yes (image-only baseline 36.7–41.3% exact match; harness 74.3–76.0%) | Motivated by isolation/reachability; valve state not mentioned on the poster page; models evaluated: Qwen3-VL-4B/8B, Gemma-4-E4B (small open models) | https://neurips.cc/virtual/2026/165026 |
| **ChatP&ID** (AIChE J. 2026) | GraphRAG over DEXPI smart P&IDs; graph input beats raw image input by 18% accuracy | Partly (compared raw images) | Path-exploration questions incl. isolation points; hand-written reference answers on a real P&ID | https://arxiv.org/pdf/2603.22528 |
| **Digitize-PID / Dataset-P&ID** (Paliwal et al. 2021) | Digitisation pipeline; 500 synthetic annotated sheets | n/a (detection) | n/a | https://arxiv.org/abs/2109.03794 |

**Takeaway:** P&ID QA exists; the 2026 NeurIPS poster already motivates isolation/reachability and reports image-only
VLMs at ~37–41% on topology questions. Our work must not be framed as "first P&ID QA". The defensible differences are
in *how tasks are constructed and validated* (below).

## 2. Adjacent synthetic visual-reasoning benchmarks

| Work | Relevant overlap | Source |
|---|---|---|
| BlindTest ("VLMs are blind") | Line intersections, path counting on primitives; 58.57% avg accuracy for 4 SOTA VLMs (2024) | https://arxiv.org/abs/2407.06581 |
| VisionGraph (ICML 2024) | Connectivity, shortest path etc. on rendered abstract graphs; 5,902 problems | https://proceedings.mlr.press/v235/li24ab.html |
| TraversalBench (2026) | Exact path traversal; self-intersections are the dominant failure source; crossings cause sharp local drops; balanced difficulty factors | https://arxiv.org/abs/2604.10999 |
| VLMs have Tunnel Vision | Non-local reasoning incl. circuit wire tracing | https://arxiv.org/html/2507.13361v2 |
| Sphinx, VBVR-Pro, EasyARC | Procedural visual puzzles with verifiable answers | see RESEARCH_REFERENCES.md |
| MeasureBench, ClockBench | Instrument reading (crowded; avoided) | see RESEARCH_REFERENCES.md |

## 3. Validity methodology we borrow (and credit)

- **Paired images with opposite answers** — NaturalBench pairs two images and two questions with alternating answers
  so blind answers fail; MMVP scores a pair only if both questions are right. (https://arxiv.org/abs/2410.14669,
  https://arxiv.org/abs/2401.06209). IsoFactory applies the idea *procedurally*: the twin differs by exactly one
  rendered symbol and the answer is recomputed, not human-annotated.
- **Blind baselines** — NaturalBench shows several VQA benchmarks are largely solvable by a blind LLM; we ship a
  `--blind` mode and constant/random baselines.
- **Controlled difficulty factors** — TraversalBench balances crossings/tortuosity; we record route crossings,
  route valves, plant size and check-valve presence per task.

## 4. Differentiation (each item backed by evidence in this repo)

| # | Feature | Evidence | Not found in sources reviewed? |
|---|---|---|---|
| D1 | **State-dependent topology**: the same drawing answers differently depending on small symbol states (valve fill, check-valve direction) | `solver.py`; `pair_state` / `pair_check` twins | Valve state not tested in PIDQA; not mentioned in TopoPID-VQA poster |
| D2 | **Two kinds of single-symbol minimal pairs**, generated and re-verified automatically (valve state; check-valve direction) | `tests/test_core.py::test_minimal_pairs_differ_in_exactly_one_symbol`; 264 paired tasks in samples/v1 | Paired-image idea exists (NaturalBench/MMVP); procedural single-symbol P&ID twins not found |
| D3 | **Operational LOTO semantics**: check valves are *not* accepted as isolation, so "no flow" ≠ "isolated" | `isolated`, `isolate_set` families; `test_isolation_semantics_ignore_check_valves` | Not found |
| D4 | **Independent pixel verifier** reading only pixels + legend + question text; **mutation-tested** (erase pipe, paint valve closed, join crossing) | 740/740 agreement on samples/v1; `tests/test_mutations.py` | PIDQA verified recovered graphs with rules + human review; not a pixel-level re-derivation of every answer |
| D5 | **Misreading attribution**: wrong answers explained by recomputing ground truth under specific misreadings (ignore valve state, ignore/reverse check direction, crossings as junctions, check-valve-as-isolation) | `analysis.py` | Not found in this form |
| D6 | **Dataset-level answer balancing** with documented class shares | `questions.Balancer`; always-yes baseline = 0.50 on every yes/no family | Standard practice; included for validity, not novelty |

## 5. Open originality risks / to-do
- Read the full TopoPID-VQA paper when available (question types, whether valve state or counterfactuals appear).
- Our drawings use a colour legend, not ISA-5.1 symbols — less realistic than real sheets. Planned: monochrome ISA-style
  variant (verifier would need shape-based valve detection).
- Misreading attribution can match by chance (a random baseline also "matches" misreadings): always report it next
  to the random baseline's rates, never alone.

## Addendum 2026-12-03 — deep-research findings (report wf-e48ff8ef)
- Closest prior work: TopoPID-VQA (arXiv 2609.05880; synthetic sheets, stateless undirected graph, isolation/counterfactual routing; image-only 36.7–41.3%), PIDQA (MAKE 2025; image not given to the LLM), ChatP&ID, PID2Graph/SynthPID, TraversalBench, "VLMs Trace Without Tracking", NaturalBench/MMVP (paired-image group accuracy).
- Not found in the sources reviewed (absence of evidence, not proof): valve open/closed state drawn in pixels changing the answer; check-valve direction; LOTO rule that check valves do not isolate; single-valve cut sets; single-symbol minimal-pair twins; pixel re-derivation of every answer.
- Originality risk: medium. Claim only the combination above; never "first P&ID benchmark". Skip multi-sheet off-page connectors (plantgraph claims it).
- Planned, not yet built: double block-and-bleed, locked-open/closed tags, legend-flip twins, scan-noise variant (needs a degradation-robust verifier — see docs/SELF_EVALUATION.md).

## Addendum 2026-12-03 (b): IsoFactory vs TopoPID-VQA and the other closest work — what is actually different
Evidence limits: TopoPID-VQA was read through its NeurIPS 2026 workshop poster page and the arXiv abstract summary, not as a full paper.
"Not mentioned" below means not mentioned in what I read; it does not prove absence. Re-check the full paper before the finale.

| Axis | TopoPID-VQA (closest) / PIDQA | IsoFactory |
|---|---|---|
| Task goal | Topology questions (connectivity, isolation/counterfactual routing) over synthetic sheets | LOTO *procedure* reasoning: what is blocked NOW given drawn valve positions, and what one action would change |
| Valve state in pixels changes the answer | Not mentioned (graph is stateless/undirected as described) | Yes: hollow vs solid symbol decides flow; every task has single-valve twins |
| Flow direction (check valves) | Not mentioned; PIDQA edges are bidirectional | Yes: one-way check valves, plus the LOTO rule that they do NOT count as isolation (two semantics deliberately kept apart) |
| Crossings vs junctions | PIDQA flags crossings as a modelling risk | Drawn explicitly (broken line vs dot); route-crossing count recorded as a difficulty factor |
| Answer provenance | Graph-derived; images not shown to the LLM in PIDQA | Graph solver AND an independent verifier that re-derives every answer from pixels + question text only (no graph, no metadata) |
| Validity testing of the benchmark itself | Not described on the poster | Pixel-mutation tests (erase pipe / flip valve / join crossing / add-remove lock), text-only leakage test with permutation null, brute-force checks of the solver, determinism across processes |
| Paired evaluation | Not described | Minimal-pair twins differing in one symbol; legend-flip twins with byte-identical image and inverted legend text (separates reading the picture from reciting a convention); pair accuracy and image-insensitivity metrics |
| Operational rules beyond reachability | Not described | Locked valves (excluded from operable cut sets), double-block isolation (min closed valves on every connection) |
| Visual variation | Not described | 3 palettes (classic / blueprint / warm) with an identical drawing standard, verified by the same pixel verifier; per-diagram line weight, cell size, font |
| Failure attribution | Not described | Wrong answers are explained by named misreadings (ignores valve state, reverses check valves, crossings-as-junctions, check valve counted as isolation, ignores flipped legend) |

What we do NOT claim: first P&ID benchmark; first isolation benchmark; real-plant scans; ISA-complete symbols; double block-and-bleed (we test double block only; no bleed valve);
multi-sheet off-page connectors; large-scale results. Real-model results are pending a free-tier run and will be reported with confidence intervals whatever they show.

## Addendum 2026-12-04 (c): the difference from TopoPID-VQA-type work, in four claims (all built and tested in this repo)
Evidence limit unchanged: TopoPID-VQA was read via its poster page and abstract summary, not the full paper; "not described" means not described there.
1. **Pixel-verified answer key.** Every reference answer is produced twice: by the graph solver that drew the picture, and by a verifier that sees only the PNG and the question text (and the public legend). samples/v2: 1131/1131 agree over 11 families; samples/v1: 740/740. Work that derives answers from the underlying graph alone cannot detect a drawing that no longer shows what the graph says.
2. **Mutation testing of the benchmark itself.** We edit pixels (erase a pipe, paint a valve closed, join a crossing, add or remove a lock) and require the verifier to track an independently edited graph: classic 176/176, warm 85/85, blueprint 85/85. The first sweep failed 9/60 and exposed a real bug (fixed, documented).
3. **Legend-flip and state twins.** Twin images differ by exactly one symbol (answer flips); legend-flip twins keep the image byte-identical and invert the legend text ("hollow = CLOSED"), so a model that recites the usual convention gets one of the pair wrong. Metrics: both-correct rate and image-insensitivity per pair. In the first real run, a small model gave the same answer to both twins on 90–100% of pairs.
4. **Operational isolation rules.** Locked valves (orange square) cannot be operated and are excluded from isolating cut sets; double-block isolation asks for two closed valves on every connection; check valves never count as isolation although they block reverse flow. We do not model bleed valves.
Not claimed: first P&ID benchmark, real scanned drawings, large-scale model comparison. Closest work to re-read before the final: TopoPID-VQA full paper, PIDQA, ChatP&ID.

## Addendum 2026-12-04 (d): TopoPID-VQA read from the arXiv HTML (arXiv:2609.05880v1) — what it is and is not
Evidence limit: fetched through a summarising tool; only the first ~100,000 of 358,118 characters were covered, and appendices A.10 (question generation) and A.11 (question families) were NOT in the text received. Statements below are limited to what that text said.
- What it is: a method paper (a Graph-Grounded Harness: recover an evidence graph, let the model query it through seven read-only operators) with a 3,000-question evaluation suite built on Digitize-PID, "five hundred synthetic full-sheet P&ID rasters"; three tiers of 1,000 questions (100 sheets, 10 questions per sheet); easy = local questions, medium/hard add bounded reachability, tag families, negation and counterfactual routing; reference answers computed only from an oracle graph; sheet-clustered bootstrap CIs, chance baselines and a leakage checklist; three small open models (Qwen3-VL-4B/8B, Gemma-4-E4B); image-only 36.7–41.3% vs harness 74.3–76.0%; single 100-sheet test partition.
- Not in the text received: valve open/closed state, check-valve direction, lock states, double block; paired or edited image variants; mutation of answers; independent (pixel-based) validation of the key. We therefore say "not described in the part we could read", not "absent".
- Different goal: TopoPID-VQA improves a model's reasoning with a recovered graph; IsoFactory is a task factory plus a validated answer key and an evaluation harness — it does not propose a model-side method.
- Different construction: oracle graph answers on a fixed dataset of 500 sheets (theirs) vs a seeded generator that can produce unlimited diagrams with an independent pixel verifier (ours).
- Overlap we should respect: both are synthetic, both ask isolation/reachability-style questions, both report intervals and chance baselines. Our results with real models are small and from a different model family, so no head-to-head comparison is made.

## Update 2026-12-05: TopoPID-VQA and PIDQA read in more depth
The evidence limit in the notes above (poster page and abstract only) is superseded for these two: I read the TopoPID-VQA arXiv HTML text (about 300,000 of 330,826 characters, so two appendices are unseen) and the PIDQA main text. Findings and the corrected comparison are in docs/PRIOR_WORK.md. One correction: PIDQA's sheets are Dataset-P&ID, a synthetic set of 500 sheets, not real plant drawings.
