#!/bin/sh
# One command once a key exists:  GEMINI_API_KEY=... sh scripts/run_eval.sh gemini:<model-name> [PLANTS] [RPM]
# Never commit keys. Failed calls are not cached, so rerunning the same command resumes.
set -e
MODEL="${1:?usage: run_eval.sh <provider:model> [plants=20] [rpm=10]}"; PLANTS="${2:-20}"; RPM="${3:-10}"
TAG=$(echo "$MODEL" | tr ':/' '__'); SUB=results/v1/subset$PLANTS; OUT=results/v1/$TAG
python -m isofactory preflight --model "$MODEL"
[ -d "$SUB" ] || python -m isofactory subset --tasks samples/v1/tasks.jsonl --plants "$PLANTS" --out "$SUB"
python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model "$MODEL" --out "$OUT" --dry-run --rpm "$RPM" || true
python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model "$MODEL" --out "$OUT" --rpm "$RPM"
python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model "$MODEL" --out "$OUT-blind" --blind --rpm "$RPM"
for B in random always-yes always-no; do
  python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model baseline:$B --out "$OUT-base-$B" >/dev/null
done
python -m isofactory report --tasks "$SUB/tasks.jsonl" "$OUT" "$OUT-blind" "$OUT-base-random" "$OUT-base-always-yes" "$OUT-base-always-no" \
    --md "results/v1/REPORT_$TAG.md"
