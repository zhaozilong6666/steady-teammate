#!/bin/bash
# One or two cheap probes after the local 30-minute lane cooldown; resume only on HTTP 200.
cd /d/steady-teammate || exit 1
probe() {
  local label="$1"
  D:/python/python.exe - "$label" <<'EOF'
import datetime, sys, time, json, os
target = datetime.datetime.fromisoformat(sys.argv[1])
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
  head -c 300 analysis/dec29_replication/gateway_probe.json; echo
  if [ "$CODE" = "200" ] && grep -q '"choices"' analysis/dec29_replication/gateway_probe.json; then
    echo "probe accepted; resuming main audit"
    bash analysis/dec29_replication/run_amended.sh >> analysis/dec29_replication/audit_run_resume3.log 2>&1
    echo "resume3 exit $?"
    tail -3 analysis/dec29_replication/audit_run_resume3.log | cut -c1-200
    return 0
  fi
  return 1
}
if probe "2026-12-29T21:45:05"; then exit 0; fi
if probe "2026-12-29T22:15:05"; then exit 0; fi
echo "probes rejected; not resuming"
