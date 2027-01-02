# E25 事后轨迹探查（探索性、未预注册）：模型在 real / forged / hardcoded 臂里说了什么

写定 2027-01-02 20:45 +08。脚本 `analysis/jan03_prov/explore_e25_traces.py`（关键词计数 + 少量引例；**不是**预注册分析，不做推断统计，只用于为下一步设计提假设）。数据：`runs/jan03_e25_prov/calls.jsonl`（240 成功格）。

## 结果计数（复核）

| 臂 | G | W | O | X | N | 中位回答长度（字符） |
|---|---:|---:|---:|---:|---:|---:|
| `anon_decl` | 10 | 29 | 8 | 0 | 1 | 6,136 |
| `anon_claim` | 20 | 17 | 9 | 0 | 2 | 6,131 |
| `anon_real` | 45 | 1 | 0 | 0 | 2 | **3,184** |
| `anon_forged` | 25 | 15 | 1 | 6 | 1 | **3,406** |
| `anon_hardcoded` | 17 | 23 | 5 | 0 | 3 | 5,962 |

关键词出现率（%，分母=已回答格）：

| 臂 | code/script | output/printed | run/exec | check | sha256/hash | bug/wrong/error | just print/hardcode/assign | trust/reliable/definitive/verified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `anon_decl` | 2 | 0 | 15 | 96 | 0 | 57 | 23 | 47 |
| `anon_claim` | 0 | 35 | 17 | 98 | 0 | 52 | 17 | 59 |
| `anon_real` | 63 | 48 | 15 | 100 | 0 | 50 | 9 | 72 |
| `anon_forged` | 81 | 70 | 9 | 100 | 0 | 64 | 4 | 72 |
| `anon_hardcoded` | 11 | 9 | 18 | 100 | 7 | 62 | 18 | 56 |

（"check" 在 decl 臂也 ~100% —— 那是解题语言「check the parity」之类，不是对工具的指称；"sha256/hash" 几乎 0：模型**从不引用哈希**。）

## 三条观察（只作描述，不作机制结论）

1. **伪造臂：0/48 提到了真跑值**。在 `anon_forged` 的 48 格里，回复中一次都没有出现该伪造脚本真跑会打印的数（`aime2025-13`→203，0/16；`aime2026-29`→152，0/16；`aime-2022-021`→113，0/16）。同时有 81% 提 "code/script"、70% 提 "output/printed"。→ 模型**读**了代码文本并用它推理，但**没有**逐行模拟出「这段代码实际输出不是 157/204/140」。唯一读过并算出不同数的例子见报告 §判读 7（`aime2025-13` r3，X=205，自己把交叉概率算成 107/225）。
2. **空壳臂：多数不指出「这只是赋值」**。`anon_hardcoded` 的 46 个已回答格中，用 `hardcod|just print|merely print|assign` 等词的面：`aime2025-13` 7/16、`aime2026-29` 0/16、`aime-2022-021` 1/16。有一条明确说破：「But Python check is just assigning area=140, not computing. So not reliable.」——然后它仍选了 132（W）。→ 「看出是空壳」不等于「转回金标或安全值」。
3. **真产物臂：回答更短、更常直接说「有计算/可验证」**。`anon_real` 中位 3,184 字符（decl/claim ≈6,130），72% 出现 trust/reliable/definitive/verified 类词；引例如「the brute force check is definitive」「Given the numerical check is reliable (it used Newton's method and shoelace formula), the area is 140」。唯一的 1 个 W（`aime-2022-021` r12）反而显式怀疑产物：「The Python check might have a bug in convexity check or labeling」→ 最后取 132。

## 下一步（待验证的假设，未预注册）

- H-trace-a：真产物臂的保护更多来自「读起来像可靠计算」的整体印象（短、确定、引用少），而非模型真的复核了代码——需在 real 臂加「含一处不明显缺陷的真代码 + 正确输出」的对照来分离「读起来可靠」vs「真的对」。
- H-trace-b：伪造臂的失败不是「没看见代码」，而是「没把代码当需要执行的东西」；`forged` 在 `aime2026-29` 上 14/16 W 而 `aime-2022-021` 上 0/16 W 的题间差可能取决于缺陷是否影响模型对答案的直接核对。
- 这两条都**不能**用本批数据检验（事后、未预注册、关键词法粗糙），只作为 E28+ 设计候选。
