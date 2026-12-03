#!/bin/sh
# End-to-end demo, no API key needed: generate -> render -> independent pixel verification -> baselines -> report.
set -e
OUT="${1:-/tmp/isofactory_demo}"
python -m isofactory generate --out "$OUT" --n 3 --seed 7 | grep -E '"(n_tasks|n_images|agree|disagree)"' || true
for M in baseline:always-yes baseline:random baseline:pixel-verifier; do
  python -m isofactory evaluate --tasks "$OUT/tasks.jsonl" --model "$M" --out "$OUT/$(echo $M | tr ':' '_')"
done
python -m isofactory report --tasks "$OUT/tasks.jsonl" "$OUT/baseline_always-yes" "$OUT/baseline_random" "$OUT/baseline_pixel-verifier" --md "$OUT/REPORT.md" >/dev/null
echo "demo report: $OUT/REPORT.md"; head -12 "$OUT/REPORT.md"
