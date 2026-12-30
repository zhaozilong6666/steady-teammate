#!/usr/bin/env bash
# After the 21:44:37 lane cooldown lifts, test whether the other free models
# on the same local gateway lane serve requests (independent quota check).
set -u
cd /d/steady-teammate || exit 2
W=$(D:/python/python.exe -c "from datetime import datetime;t=datetime(2026,12,29,21,45,25);print(max(0,int((t-datetime.now()).total_seconds())))")
sleep "$W"
KEY=$(D:/python/python.exe -c "import json,os;print(json.load(open(os.path.expanduser('~/.dsh/our-free-model/settings.json'),encoding='utf-8'))['forwardKey'])")
for M in glm-5.3-flash-free space-bunny-free deepseek-v4.1-flash-free; do
  CODE=$(curl -sS -m 60 -o "/tmp/probe_${M}.json" -w '%{http_code}' http://127.0.0.1:18899/v1/chat/completions \
    -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
    -d "{\"model\":\"$M\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with OK only.\"}],\"max_tokens\":16}")
  echo "$(date +%H:%M:%S) model=$M http=$CODE body=$(head -c 220 "/tmp/probe_${M}.json" | tr '\n' ' ')"
done
