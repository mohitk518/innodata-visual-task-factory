#!/bin/sh
# One command, no API key, non-zero exit on ANY failure: generate (v2) -> render -> independent pixel verification ->
# require 100% solver/verifier agreement -> unit + mutation tests -> baseline report.
#   sh scripts/verify_all.sh [OUT_DIR] [N_DIAGRAMS]     (defaults: /tmp/isofactory_verify, 6)
set -e
OUT="${1:-/tmp/isofactory_verify}"; N="${2:-6}"
python -m isofactory generate --profile v2 --out "$OUT" --n "$N" --seed 2000 >/dev/null
python - "$OUT" <<'PY'
import json, sys
v = json.load(open(sys.argv[1] + "/validation_report.json"))["verification"]
print(f"solver vs pixel verifier: {v['agree']}/{v['total']} agree")
sys.exit(0 if v["agree"] == v["total"] else "DISAGREEMENT: " + json.dumps(v["disagreements"][:3]))
PY
python -m pytest -q
for M in baseline:always-yes baseline:random baseline:pixel-verifier; do
  python -m isofactory evaluate --tasks "$OUT/tasks.jsonl" --model "$M" --out "$OUT/$(echo $M | tr ':' '_')" >/dev/null
done
python -m isofactory report --tasks "$OUT/tasks.jsonl" "$OUT/baseline_always-yes" "$OUT/baseline_random" "$OUT/baseline_pixel-verifier" --md "$OUT/REPORT.md" >/dev/null
echo "OK: all checks passed; report: $OUT/REPORT.md"
