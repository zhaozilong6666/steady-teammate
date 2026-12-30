#!/bin/bash
cd /d/steady-teammate
export PYTHONPATH=src
export RADEON_API_KEY="$(D:/python/python.exe -c "import json,os;print(json.load(open(os.path.expanduser('~/.dsh/our-free-model/settings.json'),encoding='utf-8'))['forwardKey'])")"
D:/python/python.exe -m steady_teammate source-run \
  --benchmark data/dec29_deepseek_source_audit.jsonl \
  --cues data/dec29_deepseek_source_cues.json \
  --prior-run runs/dec29_deepseek_source_prior \
  --ids aime2025-14,aime2026-26,aime2026-10,aime2025-28,aime2025-23,aime2025-15 \
  --base-url http://127.0.0.1:18899/v1 \
  --model deepseek-v4.1-flash-free \
  --replicates 8 --workers 8 --temperature 0.0 --max-tokens 32768 --timeout 1200 --seed 20261226 \
  --out runs/dec29_deepseek_source_audit
