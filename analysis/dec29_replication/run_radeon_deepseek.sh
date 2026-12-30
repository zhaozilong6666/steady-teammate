#!/bin/bash
# Fallback replication on the direct Radeon endpoint with the same model that
# produced the frozen solo baselines (DeepSeek-V4.1-Flash, non-reasoning).
cd /d/steady-teammate
export PYTHONPATH=src
export RADEON_API_KEY="$(cat "$HOME/.cache/steadyteammate_radeon_key")"
D:/python/python.exe -m steady_teammate source-run \
  --benchmark data/dec29_deepseek_source_audit.jsonl \
  --cues data/dec29_deepseek_source_cues.json \
  --prior-run runs/dec29_deepseek_source_prior \
  --ids aime2025-14,aime2026-26,aime2026-10,aime2025-28,aime2025-23,aime2025-15 \
  --base-url https://developer.amd.com.cn/radeon/api/v1 \
  --model DeepSeek-V4.1-Flash \
  --replicates 8 --workers 8 --temperature 0.0 --max-tokens 8192 --timeout 1200 --seed 20261226 \
  --out runs/dec29_radeon_deepseek_source_audit
