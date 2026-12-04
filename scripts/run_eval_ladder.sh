#!/bin/sh
# Model run on the relay-ladder domain (all tasks). GEMINI_API_KEY=... sh scripts/run_eval_ladder.sh gemini:<model> [RPM=10]
# Key only from the environment; never commit keys. Failed calls are not cached, so rerunning resumes.
set -e
MODEL="${1:?usage: run_eval_ladder.sh <provider:model> [rpm]}"; RPM="${2:-10}"
TAG=$(echo "$MODEL" | tr ':/' '__'); T=samples/ladder/tasks.jsonl; OUT=results/ladder/$TAG
python -m isofactory evaluate --tasks "$T" --model "$MODEL" --out "$OUT" --rpm "$RPM"
python -m isofactory evaluate --tasks "$T" --model "$MODEL" --out "$OUT-blind" --blind --rpm "$RPM"
for B in random always-yes; do python -m isofactory evaluate --tasks "$T" --model baseline:$B --out "$OUT-base-$B" >/dev/null; done
python -m isofactory report --tasks "$T" "$OUT" "$OUT-blind" "$OUT-base-random" "$OUT-base-always-yes" --md "results/ladder/REPORT_$TAG.md" >/dev/null
