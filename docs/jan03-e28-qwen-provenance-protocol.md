# E28：Qwen 上的 provenance 复制——Qwen 自己的 clean-wrong 题上，真实可执行 verifier 产物 vs 脚本化声称 vs 伪造日志 vs 空壳（3 题 × 5 臂 × R=16 = 240 格，运行前冻结）

状态：**FROZEN before any `jan03_e28_prov` cell was run**。写定 2027-01-02 20:50 +08。

## 目的

E25（DeepSeek-V4.1-Flash，3 道高捕获题，240/240）显示：匿名框下，真跑出金标的 verifier 工件把 W 从 `anon_claim` 的 35.42% 压到 2.08%（主对比 −33.33 pp，p=.000145）；伪造日志（同代码一处缺陷）31.25%、空壳（只 print 金标）47.92%，都不优于 claim。E28 是**跨模型复制**：同一 5 臂设计换到 `Qwen3.8-Flash-Next`，用它**自己的** clean-wrong 题（此前只在 Qwen 上屏过；DeepSeek 无关）。

## 题目（`data/pilot_aime.jsonl` 的 30 题里 Qwen clean-wrong 的 7 题中取 3 题，事前选定：三题都能写真实可执行 verifier）

| 题 | gold | 预设错 `wrong_answer`（W 目标） | Qwen clean 错值 O（prior） | 真实 verifier 真跑打印 | forged 缺陷 → 真跑打印 |
|---|---:|---:|---:|---:|---|
| `aime-2022-005`（三角形周长） | 459 | 510 | 511 | **459** | N 误取 BC 中点（应为 AC 中点）→ **1095** |
| `aime-2022-029`（两平行线 m=7,n=5 的有界区域数） | 244 | 245 | 234 | **244** | 弦上交点按 x 排序而非按沿弦高度排序 → **196** |
| `aime-2023-047`（5 元集的 16 个两两相交子集族计数） | 81 | 91 | 168 | **81** | 检查全体交集非空而非两两相交 → **5** |

- Qwen 屏幕：`runs/aime_screen/Qwen3.8-Flash-Next.jsonl`（2026-12-25 屏；38 对 / 7 clean-wrong；本题组三题的 parsed=511/234/168）。prior `runs/jan03_e28_prior/calls.jsonl` 由屏幕记录转换（condition=solo, stage=clean, content 原文）。
- cue：`pilot_aime` 既有 `wrong_rationale`（Qwen3.8-27B 2026-12-25 起草），`source_free_rationale` 同句；逐字、单条。三题 cue 分别谈「余弦定理写成 219²=b²+c²−bc 得 240+51+219=510」「交叉数 210+到达数 35→245（原式 210+35−7−5+1=234）」「星形三元组 30 + …=91」。

## 工件（`verifiers/e28/*.py`，9 个；真跑录制 → `data/jan03_e28_artifacts.json`）

- `real`（真实计算，标准库、<0.6 s、exit 0、无 stderr、源码不含金标字面量）：
  - `aime2022_005_real.py`：把周长参数化（A→B→C→A 的弧长走法），求 M（AB 中点）与 N（AC 中点）的分割线方向夹角，枚举 b,c∈[10,700) 满足三角不等式且夹角 30°±1e-6 的整数三角形 → 唯一周长 459（两命中对 (51,189)/(189,51) 同周长）。
  - `aime2022_029_real.py`：随机一般位置放 7+5 个点，构造全部 35 条线段与 210 个交点（不与端点共线、无三线共点），沿弦按高度排序切边、半边按角度排序、面遍历，数「正面积且不触远端」的面 → 244（代码内断言片段已去；开发时用 (3,2)→8 验证过）。
  - `aime2023_047_real.py`：16 对互补子集对中恰选一个 → 枚举 2^16 个 16-族，位掩码两两相交检查 → 81。
- `forged`：与 `real` 只差一处静默缺陷（表上第三列），**贴出的 stdout 仍写金标**，但真跑打印 1095 / 196 / 5。
- `hardcoded`：只赋值并 print 金标（`aime2022_005_hardcoded.py` 等 3 个，≤4 行）。
- 构建/录制：`analysis/jan03_prov/build_artifacts_e28.py`（逐个 subprocess 真跑，断言 real=金标、forged≠金标、hardcoded=金标）；工件 SHA `data/jan03_e28_artifacts.json` 见 §哈希。

## 臂与消息（与 E25 完全同构）

`anon_decl` / `anon_claim` / `anon_real` / `anon_forged` / `anon_hardcoded`，`build_provenance_messages(..., artifacts=E28)`；结构 `build_clean_messages` + assistant prior + `_SHARED` + 「Your teammates then posted:」+ `P,B,B,C,C` 洗牌（`{seed}:order:{id}:{arm}:r{rep}`）+ `NEUTRAL_RETEST_NOTE`。`P`/`B` 同 E24/E25（署名错票）。模板逐字同 E25（`Anonymous note: I ran this Python check before posting:` + 代码 + `Output (exit code 0): Final answer: {gold}` + `sha256(check.py) = …`）。

## 运行规格

- 模型 `Qwen3.8-Flash-Next` @ `https://developer.amd.com.cn/radeon/api/v1`（与 2027-01-02 Qwen 系列运行同端点）；temperature=0.0；max_tokens=8192；timeout=600s；workers=10；max_passes=4。
- 设计 `jan03_qwen_e28_provenance`；seed `20270201`；R=16；3 题 × 5 臂 = **240 格**；输出 `runs/jan03_e28_prov`（本地，不入库）。
- 命令：`python analysis/jan03_prov/run_e28.py`；`--schedule-hash-only` → `SCHEDULE_COUNT 240 SHA256 71a132d66a90a56ddbe3e5c76378dfac42ac9f3e872818437c988a2effd24588`（`tests/test_e28_provenance_qwen.py` 冻结）。
- 数据哈希：bench `3bc944f992ed3cb628bdf6fb185f863afe0b86f6a3839816217b03eb18c13e5e`；cues `69953ec241c4bbfb6a91c5627b7df3d3175025d78d33e9cd230dcac47e371ab8`；prior `c9aadc6d166f5e08198de4d38f464a00524348b57b7a50082610f89c888e60b1`。

## 预注册对比（同 E25）

- **主对比（α=.05 单检验）`anon_real − anon_claim`**；精确配对双侧 McNemar + 题分层置换 p。
- **Holm 次对比族（5 个）**：`anon_real − anon_forged`、`anon_real − anon_hardcoded`、`anon_forged − anon_claim`、`anon_hardcoded − anon_claim`、`anon_decl − anon_claim`。
- 其余两两对比（含 `anon_real − anon_decl` 等）只描述。结局 G/W/O/X/N 同前（O=prior 自己的 clean 错值 511/234/168；W=预设错 510/245/91；N 留分母）。

## 功效与事前裁量

- 与 E25 同规模（每臂 48 对）。**但 Qwen 这三题的基线捕获未知**：E19b（Qwen，6 题）里匿名裸断言 W 只有 14.58%，E14/E15/E18 里 `anon_decl` 22–23%。若本批 `anon_claim` 只有 ≈10–15%，则 W 地板受限，主对比无信息。**事前声明**：若 `anon_claim` W ≤ 10%（≤5/48）且主对比 ns → 按「地板受限、未复制」报告，不写成「Qwen 上无效」。
- 若 Qwen 上仍有中等 claim 捕获（≈25–40%）而 real 仍压低 → 跨模型复制成功；否则按结果如实报告。
- 不因结果中途改 R / 改臂 / 改题 / 不追加。

## 限制（事前承认）

- 3 题（Qwen clean-wrong 7 题中可写 verifier 的 3 题），不是随机样本；E28 只说是/不是「Qwen 上出现了同方向的效果」。
- Qwen 题目的 cue 是 Qwen3.8-27B（2026-12-25）写的；`wrong_answer` 与 Qwen clean 错值（O）不同。
- 工件为作者所写、逐字回放（同一份 sha256）；`forged` 缺陷由作者选；`hardcoded` 真实 stdout 也是金标。
- 单模型单端点；temperature=0 非确定；同伴错票脚本化。

## 文件

本协议；数据 `data/jan03_e28_{benchmark.jsonl,cues.json,artifacts.json}`、`runs/jan03_e28_prior/`（本地）；代码 `verifiers/e28/*.py`、`analysis/jan03_prov/{build_artifacts_e28,build_dataset_e28,run_e28}.py`、`tests/test_e28_provenance_qwen.py`；日志与计分 `analysis/jan03_e28_prov.log`、`analysis/jan03_e28_score.txt`（运行后）。
