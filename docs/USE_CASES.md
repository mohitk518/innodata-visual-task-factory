# Use cases — who runs IsoFactory and what they do with it
Intended users only; there are no adopters yet. Each case lists the exact command and the output used.

1. **Model-evaluation team** — wants to know whether a vision model reads isolation-critical symbols.
   `sh scripts/run_eval.sh gemini:<model> 20 10` (or the Anthropic/OpenAI adapters) → `results/v2/REPORT_<model>.md`: accuracy per question family with 95% intervals, blind-vs-image gap, twin metrics (both-correct, image-insensitivity), and named misreadings (reverses check valves, ignores the flipped legend, ignores valve state). Typical decision: "do not rely on this model for valve-state questions without step-by-step prompting" (our first runs: 9/21 → 14/21 with step-by-step on a small model).
2. **P&ID / lock-out safety team** — wants evidence of where an AI drawing assistant fails before trialling it.
   Same report; they look at the check-valve and legend-flip rows, not the average. The twins show whether an answer changed because the drawing changed.
3. **Dataset builder** — wants a labelled image-question set whose answers can be trusted.
   `python -m isofactory generate --profile v2 --n 100 --seed <s>` then `python tools/revalidate.py <dir>` → every key re-derived from pixels; `tools/mutation_sweep.py` shows the verifier follows edits. They reuse the recipe: generate → solve → verify without the generator → mutate → report.
4. **Benchmark maintainer / CI** — wants regressions caught.
   `sh scripts/verify_all.sh` exits non-zero on any solver/verifier disagreement or failing test.

**What it saves (as designed; not measured with users):** a model team does not hand-label isolation questions or argue about the key, because every answer is checked from the pixels; an engineer or EPC team can see which symbols an assistant misreads before trusting it; an evaluation team gets twin and blind controls without extra work.

Limits: synthetic diagrams, three domains (P&ID, single-line, relay ladder); a model score here says nothing about real scanned drawings.
