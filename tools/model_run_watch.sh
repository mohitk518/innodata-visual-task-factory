#!/bin/sh
# Resumable free-tier model run. GEMINI_API_KEY=... sh tools/model_run_watch.sh gemini-3.8-flash
# Loops: preflight; if the quota allows, runs every pass (cache.jsonl resumes, finished tasks are never re-sent);
# on HTTP 429 it sleeps and tries again. Progress is written to results/model_run_progress_<model>.json (counts only, no key).
MODEL="${1:?model}"; export PYTHONPATH=.
P=results/model_run_progress_$MODEL.json
count() { [ -f "$1/cache.jsonl" ] && python -c "
import json,sys
ok=set()
for l in open('$1/cache.jsonl'):
    r=json.loads(l)
    if not r.get('error'): ok.add(r.get('key') or r.get('task_id') or r.get('id'))
print(len(ok))" || echo 0; }
while :; do
  A=$(count results/v2/gemini_$MODEL); B=$(count results/v2/gemini_$MODEL-blind); C=$(count results/ladder/gemini_$MODEL); D=$(count results/ladder/gemini_$MODEL-blind)
  ST=running
  if python -m isofactory preflight --model gemini:$MODEL >/dev/null 2>&1; then
    python -m isofactory evaluate --tasks results/v2/subset20/tasks.jsonl --model gemini:$MODEL --out results/v2/gemini_$MODEL --rpm 6 >/dev/null 2>&1
    python -m isofactory evaluate --tasks samples/ladder/tasks.jsonl --model gemini:$MODEL --out results/ladder/gemini_$MODEL --rpm 6 >/dev/null 2>&1
    python -m isofactory evaluate --tasks results/v2/subset20/tasks.jsonl --model gemini:$MODEL --out results/v2/gemini_$MODEL-blind --blind --rpm 6 >/dev/null 2>&1
    python -m isofactory evaluate --tasks samples/ladder/tasks.jsonl --model gemini:$MODEL --out results/ladder/gemini_$MODEL-blind --blind --rpm 6 >/dev/null 2>&1
  else ST=quota_429_waiting; fi
  A=$(count results/v2/gemini_$MODEL); B=$(count results/v2/gemini_$MODEL-blind); C=$(count results/ladder/gemini_$MODEL); D=$(count results/ladder/gemini_$MODEL-blind)
  printf '{"model":"%s","status":"%s","updated":"%s","pid_image":"%s/238","pid_blind":"%s/238","ladder_image":"%s/90","ladder_blind":"%s/90"}\n' "$MODEL" "$ST" "$(date -u +%FT%TZ)" "$A" "$B" "$C" "$D" > $P
  [ "$A" -ge 238 ] && [ "$B" -ge 238 ] && [ "$C" -ge 90 ] && [ "$D" -ge 90 ] && break
  sleep 600
done
