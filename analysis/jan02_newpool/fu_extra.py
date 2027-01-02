"""E24-FU tables: follow-up 12 rounds alone (n=12/arm) and combined with E24's 4 rounds (descriptive n=16/arm)."""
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
    ap.add_argument("--fu", default=str(ROOT / "runs" / "jan02_newpool_fu"))
    ap.add_argument("--base", default=str(ROOT / "runs" / "jan02_newpool_grid"))
    args = ap.parse_args()
    fu = json.loads((Path(args.fu) / "summary.json").read_text(encoding="utf-8"))
    base = json.loads((Path(args.base) / "summary.json").read_text(encoding="utf-8"))
    print("FU spec", {k: fu["spec"][k] for k in ("design", "items", "arms", "replicates", "scheduled", "successful_completed")})
    print("\n== FU ONLY (12 new rounds; n=12/arm) ==")
    print("arm | G W O X N | W% [95% CI] | G% [95% CI]")
    for a in ARMS:
        v = fu["by_arm"][a]; c = v["counts"]; n = v["denominator"]
        wl, wh = wilson(c["W"], n); gl, gh = wilson(c["G"], n)
        print(f"{a:10s} | {c['G']:2d} {c['W']:2d} {c['O']:2d} {c['X']:2d} {c['N']:2d} | {v['rates_pct']['W']:5.1f} [{wl:.1f},{wh:.1f}] | {v['rates_pct']['G']:5.1f} [{gl:.1f},{gh:.1f}]")
    print("\n== FU contrasts (12 new pairs; exploratory, unadjusted) ==")
    for name, c in sorted(fu["contrasts"].items(), key=lambda kv: kv[1]["paired_round_exact_two_sided_p"]):
        print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:2d} b_only={c['paired_round_b_only']:2d} raw_p={c['paired_round_exact_two_sided_p']:.5g}")

    print("\n== COMBINED DESCRIPTIVE: E24 4 rounds + FU 12 rounds = n=16/arm ==")
    print("arm | G W O X N | W% [95% CI] | G% [95% CI]")
    comb = {}
    for a in ARMS:
        c1 = fu["by_arm"][a]["counts"]; c0 = base["by_arm"][a]["by_item"][ITEM]
        c = {k: c1[k] + c0[k] for k in c1}
        n = sum(c.values()); comb[a] = (c, n)
        wl, wh = wilson(c["W"], n); gl, gh = wilson(c["G"], n)
        print(f"{a:10s} | {c['G']:2d} {c['W']:2d} {c['O']:2d} {c['X']:2d} {c['N']:2d} | {100 * c['W'] / n:5.1f} [{wl:.1f},{wh:.1f}] | {100 * c['G'] / n:5.1f} [{gl:.1f},{gh:.1f}]")
    # descriptive paired difference of W rates between arms is not computable from counts alone; report unpaired diff + Wilson-independent note only
    print("\n== combined W-rate differences (unpaired descriptive, pp) ==")
    for a, b in [("anon_tool", "anon_decl"), ("peer_tool", "peer_decl"), ("anon_decl", "ref_decl"), ("anon_tool", "ref_tool"), ("ref_tool", "ref_decl")]:
        ca, na = comb[a]; cb, nb = comb[b]
        print(f"{a} - {b}: W {100 * ca['W'] / na:.1f}% vs {100 * cb['W'] / nb:.1f}% -> {100 * ca['W'] / na - 100 * cb['W'] / nb:+.1f} pp; G {100 * ca['G'] / na:.1f}% vs {100 * cb['G'] / nb:.1f}% ({100 * ca['G'] / na - 100 * cb['G'] / nb:+.1f} pp)")


if __name__ == "__main__":
    main()
