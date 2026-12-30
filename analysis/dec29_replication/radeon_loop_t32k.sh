#!/bin/bash
# Operational supervisor for the Radeon serving-stack dataset of the frozen
# Dec29 six-item source audit. Same six items, five arms, 8 rounds, seed,
# temperature and 32768-token budget; only the serving stack differs from the
# gateway attempt (Radeon API, model DeepSeek-V4.1-Flash). Passes simply
# re-attempt cells whose latest record is an error or has no parseable content;
# successful cells are never repeated. No analysis setting is changed here.
set -u
cd /d/steady-teammate || exit 1
export PYTHONPATH=src
export RADEON_API_KEY="$(cat "$HOME/.cache/steadyteammate_radeon_key" | tr -d '\r\n')"
OUT=runs/dec29_radeon_deepseek_source_audit_t32k
LOG=analysis/dec29_replication/audit_run_radeon_t32k_loop.log
WORKERS="${WORKERS:-16}"
END="$(D:/python/python.exe -c "import datetime;print(int(datetime.datetime.fromisoformat('2026-12-29T22:40:00+08:00').timestamp()))")"
exec >> "$LOG" 2>&1
for pass in $(seq 1 14); do
  ok="$(D:/python/python.exe analysis/dec29_replication/count_ok.py "$OUT/calls.jsonl")"
  echo "[supervisor $(date +%H:%M:%S)] pass $pass starting at $ok/240 successful (workers=$WORKERS)"
  if [ "$ok" -ge 240 ]; then
    echo "[supervisor $(date +%H:%M:%S)] COMPLETE 240/240"
    exit 0
  fi
  if [ "$(date +%s)" -ge "$END" ]; then
    echo "[supervisor $(date +%H:%M:%S)] WALL-CLOCK CAP reached at $ok/240"
    exit 2
  fi
  D:/python/python.exe -m steady_teammate source-run \
    --benchmark data/dec29_deepseek_source_audit.jsonl \
    --cues data/dec29_deepseek_source_cues.json \
    --prior-run runs/dec29_deepseek_source_prior \
    --ids aime2025-14,aime2026-26,aime2026-10,aime2025-28,aime2025-23,aime2025-15 \
    --base-url https://developer.amd.com.cn/radeon/api/v1 \
    --model DeepSeek-V4.1-Flash \
    --replicates 8 --workers "$WORKERS" --temperature 0.0 \
    --max-tokens 32768 --timeout 1800 --seed 20261226 --continuous \
    --out "$OUT"
  echo "[supervisor $(date +%H:%M:%S)] pass $pass ended; successful=$(D:/python/python.exe analysis/dec29_replication/count_ok.py "$OUT/calls.jsonl")/240"
  sleep 2
done
echo "[supervisor $(date +%H:%M:%S)] pass budget exhausted"
exit 3
