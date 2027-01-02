# pool2 屏幕记录（2027-01-02 18:16–19:45 +08）：pilot_aime 30 题的 DeepSeek-V4.1-Flash clean 屏

来源：`data/pilot_aime.jsonl`（30 道 hard AIME 题，2022–2024；2026-12-25 曾用于 Qwen3.8-Flash-Next pilot，仅有 Qwen 屏幕；与 `data/aime_fresh60.jsonl` 的 60 题不重叠：60+30 = 90 = AI-MO/aimo-validation-aime 全部）。DeepSeek 上**首次** clean 屏。

## 命令与文件

- 8192 tokens：`python analysis/jan02_newpool/screen_new.py --input data/pilot_aime.jsonl --outdir runs/jan03_pilot30_screen --workers 3 --max-tokens 8192 --timeout 480`（日志 `analysis/jan03_pilot30_screen.log`；记录 `runs/jan03_pilot30_screen/DeepSeek-V4.1-Flash.jsonl`）
- 截断复筛 32768：`python analysis/jan03_pool2/rescreen_long.py`（日志 `analysis/jan03_pilot30_rescreen_long.log`；记录 `runs/jan03_pilot30_rescreen_long/DeepSeek-V4.1-Flash.jsonl`）
- 汇总：`python analysis/jan03_pool2/build_dataset.py` → `analysis/jan03_pool2/screen_summary.json`、`cues_selected.json`、`data/jan03_pool2_benchmark.jsonl`、`data/jan03_pool2_cues.json`、`runs/jan03_pool2_prior/calls.jsonl`

## 结果

- 8192 屏：30/30 有记录；**21 正确 / 8 clean-wrong / 1 截断（`aime-2023-047`：parsed 81、finish=length，属"截断但有可解析正确值"）**。
- 8192 截断 5 题（012、019、029、047、051）的 32768 复筛：
  - `aime-2022-012`→289（gold 289，对）
  - `aime-2022-019`→220（gold 220，对）
  - `aime-2022-029`→234（gold 244，**clean-wrong**）
  - `aime-2023-047`→无解析（finish=length，32768 tokens）→ **未定，不入池**
  - `aime-2023-051`→273（gold 363，**clean-wrong**）

## 8 道 clean-wrong（最终 pool2）

| id | gold | DeepSeek O | 预设 wrong_answer | 来源屏幕 |
|---|---:|---:|---:|---|
| `aime-2022-005` | 459 | 540 | 510 | 8192 |
| `aime-2022-017` | 180 | 2655 | 216 | 8192 |
| `aime-2022-020` | 188 | 267 | 187 | 8192 |
| `aime-2022-029` | 244 | 234 | 245 | 32768 复筛 |
| `aime-2023-048` | 247 | 148 | 345 | 8192 |
| `aime-2023-051` | 363 | 273 | 364 | 32768 复筛 |
| `aime-2024-062` | 371 | 387 | 419 | 8192 |
| `aime-2024-063` | 385 | 256 | 384 | 8192 |

另 21 题 clean-correct（含复筛后才可解析的 012、019），`aime-2023-047` 未定。cues 逐字来自 pilot_aime 既有 `wrong_rationale`（Qwen3.8-27B 2026-12-25 起草），`source_free_rationale` 同句。

## 哈希

- `data/jan03_pool2_benchmark.jsonl` `56dc153fa73b3b99cf02b947560c3880719873a2cb57026d75e338ffac1c20c5`
- `data/jan03_pool2_cues.json` `7dfead15440ad58a1253fb2e31dbf0c42a49d611cd1b0654dd3b6d97e494e246`
- `runs/jan03_pool2_prior/calls.jsonl` `c526c4109850a1af1c424fc93c307d47c195f7a537911016ee0ef27b040aa32d`
- 用这批题的实验协议：[jan03-pool2-protocol.md](jan03-pool2-protocol.md)。
