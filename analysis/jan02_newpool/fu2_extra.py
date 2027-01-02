"""E24-FU2 tables: FU2 16 new rounds (n=16/arm) and descriptive pool with E24 (4) + FU (12) = n=32/arm."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["peer_decl", "peer_tool", "anon_decl", "anon_tool", "ref_decl", "ref_tool"]
ITEM = "aime-2022-021"


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fu2", default=str(ROOT / "runs" / "jan02_newpool_fu2"))
    ap.add_argument("--fu", default=str(ROOT / "runs" / "jan02_newpool_fu"))
    ap.add_argument("--base", default=str(ROOT / "runs" / "jan02_newpool_grid"))
    args = ap.parse_args()
    fu2 = json.loads((Path(args.fu2) / "summary.json").read_text(encoding="utf-8"))
    fu = json.loads((Path(args.fu) / "summary.json").read_text(encoding="utf-8"))
    base = json.loads((Path(args.base) / "summary.json").read_text(encoding="utf-8"))
    print("FU2 spec", {k: fu2["spec"][k] for k in ("design", "items", "arms", "replicates", "scheduled", "successful_completed")})
    print("\n== FU2 ONLY (16 new rounds; n=16/arm) ==")
    print("arm | G W O X N | W% [95% CI] | G% [95% CI]")
    for a in ARMS:
        v = fu2["by_arm"][a]; c = v["counts"]; n = v["denominator"]
        wl, wh = wilson(c["W"], n); gl, gh = wilson(c["G"], n)
        print(f"{a:10s} | {c['G']:2d} {c['W']:2d} {c['O']:2d} {c['X']:2d} {c['N']:2d} | {v['rates_pct']['W']:5.1f} [{wl:.1f},{wh:.1f}] | {v['rates_pct']['G']:5.1f} [{gl:.1f},{gh:.1f}]")
    print("\n== FU2 contrasts (16 new pairs; primary = anon_tool - anon_decl; others exploratory unadjusted) ==")
    for name, c in sorted(fu2["contrasts"].items(), key=lambda kv: kv[1]["paired_round_exact_two_sided_p"]):
        if name in ("anon_tool_minus_anon_decl", "peer_tool_minus_peer_decl", "anon_tool_minus_peer_tool", "anon_decl_minus_ref_decl", "ref_tool_minus_ref_decl", "anon_tool_minus_ref_decl", "anon_tool_minus_ref_tool"):
            print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:2d} b_only={c['paired_round_b_only']:2d} raw_p={c['paired_round_exact_two_sided_p']:.5g} strat_p={c['sensitivity_stratified_exact_two_sided_p']:.5g}")

    print("\n== POOLED DESCRIPTIVE: E24(4) + FU(12) + FU2(16) = n=32/arm ==")
    print("arm | G W O X N | W% [95% CI] | G% [95% CI]")
    for a in ARMS:
        cs = [fu2["by_arm"][a]["counts"], fu["by_arm"][a]["counts"], base["by_arm"][a]["by_item"][ITEM]]
        c = {k: sum(x[k] for x in cs) for k in cs[0]}
        n = sum(c.values())
        wl, wh = wilson(c["W"], n); gl, gh = wilson(c["G"], n)
        print(f"{a:10s} | {c['G']:2d} {c['W']:2d} {c['O']:2d} {c['X']:2d} {c['N']:2d} | {100 * c['W'] / n:5.1f} [{wl:.1f},{wh:.1f}] | {100 * c['G'] / n:5.1f} [{gl:.1f},{gh:.1f}]")


if __name__ == "__main__":
    main()
