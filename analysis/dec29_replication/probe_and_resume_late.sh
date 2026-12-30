#!/usr/bin/env bash
# Wait for the gateway's free-lane cooldown to lift (21:14:28 +08), probe
# once with a tiny request, and resume the frozen audit only if the lane is
# serving again. Otherwise exit 3 with a one-line verdict.
set -u
cd /d/steady-teammate || exit 2
W=$(D:/python/python.exe -c "from datetime import datetime;t=datetime(2026,12,29,21,44,42);print(max(0,int((t-datetime.now()).total_seconds())))")
echo "sleeping ${W}s until 21:14:29"
sleep "$W"
date +%H:%M:%S
KEY=$(D:/python/python.exe -c "import json,os;print(json.load(open(os.path.expanduser('~/.dsh/our-free-model/settings.json'),encoding='utf-8'))['forwardKey'])")
CODE=$(curl -sS -m 30 -o /tmp/lane_probe.json -w '%{http_code}' http://127.0.0.1:18899/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4.1-flash-free","messages":[{"role":"user","content":"Say OK only."}],"max_tokens":16}')
echo "probe HTTP $CODE"
if [ "$CODE" = "200" ]; then
  bash analysis/dec29_replication/run_amended.sh >> analysis/dec29_replication/audit_run_resume2.log 2>&1
  echo "resume2 exit $?"
  tail -1 analysis/dec29_replication/audit_run_resume2.log | cut -c1-160
else
  cut -c1-300 /tmp/lane_probe.json; echo
  echo "LANE_STILL_BLOCKED HTTP $CODE"
  exit 3
fi
