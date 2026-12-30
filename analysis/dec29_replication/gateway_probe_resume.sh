#!/bin/bash
# Wait for the local free-lane quota cooldown to lift, probe once, and only if
# the upstream accepts the probe resume the cached source-audit run.
cd /d/steady-teammate || exit 1
D:/python/python.exe - <<'EOF'
import datetime, time, json, os
target = datetime.datetime(2026, 12, 29, 21, 14, 35)
now = datetime.datetime.now()
if target > now:
    time.sleep((target - now).total_seconds())
a = json.load(open(os.path.expanduser('~/.dsh/our-free-model/availability.json'), encoding='utf-8'))
print('probe start', datetime.datetime.now().isoformat(timespec='seconds'), 'lane', (a.get('lane') or {}).get('state'), flush=True)
EOF
KEY="$(D:/python/python.exe -c "import json,os;print(json.load(open(os.path.expanduser('~/.dsh/our-free-model/settings.json'),encoding='utf-8'))['forwardKey'])")"
CODE=$(curl -sS -m 240 -o analysis/dec29_replication/gateway_probe.json -w "%{http_code}" \
  http://127.0.0.1:18899/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4.1-flash-free","messages":[{"role":"user","content":"Reply with the single word: ok"}],"temperature":0.0,"max_tokens":32}')
echo "probe http=$CODE at $(date '+%H:%M:%S')"
head -c 400 analysis/dec29_replication/gateway_probe.json; echo
if [ "$CODE" = "200" ] && grep -q '"choices"' analysis/dec29_replication/gateway_probe.json; then
  echo "probe accepted; resuming main audit"
  bash analysis/dec29_replication/run_amended.sh >> analysis/dec29_replication/audit_run_resume2.log 2>&1
  echo "resume2 exit $?"
  tail -3 analysis/dec29_replication/audit_run_resume2.log | cut -c1-200
else
  echo "probe rejected; not resuming"
fi
