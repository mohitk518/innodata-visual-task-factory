#!/bin/sh
# Small model run on the single-line-diagram domain.  GEMINI_API_KEY=... sh scripts/run_eval_sld.sh gemini:<model> [PLANTS=4] [RPM=10]
# Never commit keys. Failed calls are not cached, so rerunning resumes.
set -e
MODEL="${1:?usage: run_eval_sld.sh <provider:model> [plants=4] [rpm=10]}"; PLANTS="${2:-4}"; RPM="${3:-10}"
TAG=$(echo "$MODEL" | tr ':/' '__'); SUB=results/sld/subset$PLANTS; OUT=results/sld/$TAG
[ -d "$SUB" ] || python tools/sld_subset_report.py subset samples/sld "$SUB" "$PLANTS"
python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model "$MODEL" --out "$OUT" --rpm "$RPM"
python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model "$MODEL" --out "$OUT-blind" --blind --rpm "$RPM"
for B in random always-yes; do python -m isofactory evaluate --tasks "$SUB/tasks.jsonl" --model baseline:$B --out "$OUT-base-$B" >/dev/null; done
python tools/sld_subset_report.py report "$SUB/tasks.jsonl" "$OUT" "$OUT-blind" "$OUT-base-random" "$OUT-base-always-yes" | tee "results/sld/REPORT_$TAG.txt"
