"""Side-by-side descriptive summary of the three DeepSeek grid batches (E20/E21/E22)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ["jan02_dsgrid_qwen", "jan02_dsgrid_rep", "jan02_dsgrid_rep2"]
ARMS = ["peer_decl", "peer_tool", "anon_decl", "anon_tool", "ref_decl", "ref_tool"]


def main() -> None:
    summaries = {r: json.loads((ROOT / "runs" / r / "summary.json").read_text(encoding="utf-8")) for r in RUNS
                 if (ROOT / "runs" / r / "summary.json").exists()}
    print("batch | arm | n | G W O X N | W% | G%")
    pooled = {a: {k: 0 for k in "GW OXN".replace(" ", "")} for a in ARMS}
    n = {}
    for run, s in summaries.items():
        for a in ARMS:
            v = s["by_arm"][a]; c = v["counts"]; nn = v["denominator"]; n[a] = n.get(a, 0) + nn
            for k in pooled[a]:
                pooled[a][k] += c[k]
            print(run, a, nn, c, f"{v['rates_pct']['W']:.2f}", f"{v['rates_pct']['G']:.2f}", sep=" | ")
    print("\nPOOLED descriptive across", len(summaries), "batches (NOT an independent-sample test):")
    for a in ARMS:
        c = pooled[a]; nn = n[a]
        print(a, nn, c, f"W={100*c['W']/nn:.2f}%", f"G={100*c['G']/nn:.2f}%")
    print("\nPER-ITEM pooled (exploratory):")
    for item in ["aime2025-13", "aime2026-29"]:
        print("item", item)
        for a in ARMS:
            tot = {k: 0 for k in "GWOXN"}
            for s in summaries.values():
                for k, v in s["by_arm"][a]["by_item"][item].items():
                    tot[k] += v
            nn = sum(tot.values())
            print(f"  {a:10s} n={nn} W={tot['W']} ({100*tot['W']/nn:.1f}%) G={tot['G']} ({100*tot['G']/nn:.1f}%) O={tot['O']} N={tot['N']}")
    print("\nPRIMARY by batch:")
    for run, s in summaries.items():
        c = s["contrasts"]["anon_tool_minus_anon_decl"]
        print(run, c["difference_pp"], c["paired_round_a_only"], c["paired_round_b_only"],
              c["paired_round_exact_two_sided_p"], c["sensitivity_stratified_exact_two_sided_p"])


if __name__ == "__main__":
    main()
