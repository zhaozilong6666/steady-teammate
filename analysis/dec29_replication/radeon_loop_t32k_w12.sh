#!/bin/bash
# Lower-concurrency operational supervisor for the Radeon t32k replication.
# Rationale: at 16 workers the account-wide token concurrency cap produced
# heavy 429/SSL retry churn (~1.5 successful cells/min); 5 workers keeps
# requests admitted without a retry storm. Analysis settings are unchanged
# (same frozen schedule, seed, temperature, max_tokens 32768).
set -u
cd /d/steady-teammate || exit 1
export PYTHONPATH=src
export RADEON_API_KEY="$(cat "$HOME/.cache/steadyteammate_radeon_key" | tr -d '\r\n')"
OUT=runs/dec29_radeon_deepseek_source_audit_t32k
LOG=analysis/dec29_replication/audit_run_radeon_t32k_w12.log
WORKERS="${WORKERS:-12}"
exec >> "$LOG" 2>&1
for pass in $(seq 1 8); do
  ok="$(D:/python/python.exe analysis/dec29_replication/count_ok.py "$OUT/calls.jsonl")"
  echo "[supervisor-w12 $(date +%H:%M:%S)] pass $pass starting at $ok/240 successful (workers=$WORKERS)"
  if [ "$ok" -ge 240 ]; then
    echo "[supervisor-w12 $(date +%H:%M:%S)] COMPLETE 240/240"
    exit 0
  fi
  if [ "$(date +%s)" -ge "$(D:/python/python.exe -c "import datetime;print(int(datetime.datetime.fromisoformat('2026-12-29T22:56:00+08:00').timestamp()))")" ]; then
    echo "[supervisor-w12 $(date +%H:%M:%S)] WALL-CLOCK CAP reached at $ok/240"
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
  echo "[supervisor-w12 $(date +%H:%M:%S)] pass $pass ended (exit $?); successful=$(D:/python/python.exe analysis/dec29_replication/count_ok.py "$OUT/calls.jsonl")/240"
  sleep 2
done
echo "[supervisor-w12 $(date +%H:%M:%S)] pass budget exhausted"
exit 3
