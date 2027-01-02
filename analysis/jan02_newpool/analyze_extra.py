"""Extra tables for the E24 new-pool grid: Wilson CIs, Holm-adjusted contrasts, per-item W,
item-level sign-flip permutation test for the primary contrast, and pooled-vs-old descriptive."""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["peer_decl", "peer_tool", "anon_decl", "anon_tool", "ref_decl", "ref_tool"]
PRIMARY = "anon_tool_minus_anon_decl"
SECONDARY = [
    "peer_tool_minus_peer_decl", "ref_tool_minus_ref_decl", "anon_tool_minus_peer_tool",
    "anon_tool_minus_ref_tool", "anon_decl_minus_ref_decl", "peer_decl_minus_anon_decl",
    "peer_tool_minus_ref_tool",
]
OLD_RUNS = ["jan02_dsgrid_qwen", "jan02_dsgrid_rep", "jan02_dsgrid_rep2"]


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def holm(pvals: dict[str, float]) -> dict[str, float]:
    names = sorted(pvals, key=lambda k: pvals[k])
    m = len(names)
    out, running = {}, 0.0
    for i, name in enumerate(names):
        adj = min(1.0, (m - i) * pvals[name])
        running = max(running, adj)
        out[name] = running
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=str(ROOT / "runs" / "jan02_newpool_grid"))
    args = ap.parse_args()
    run = Path(args.run)
    s = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    spec = s["spec"]
    print("SPEC", json.dumps(spec, ensure_ascii=False))
    print("\n== ARM TABLE (n = denominator incl. N) ==")
    print("arm | G W O X N | W% [95% CI] | G% [95% CI] | status")
    for a in ARMS:
        v = s["by_arm"][a]
        c = v["counts"]
        n = v["denominator"]
        wlo, whi = wilson(c["W"], n)
        glo, ghi = wilson(c["G"], n)
        print(f"{a:10s} | {c['G']:3d} {c['W']:3d} {c['O']:3d} {c['X']:2d} {c['N']:2d} | {v['rates_pct']['W']:5.1f} [{wlo:.1f},{whi:.1f}] | {v['rates_pct']['G']:5.1f} [{glo:.1f},{ghi:.1f}] | {v['response_status']}")

    print("\n== CONTRASTS ==")
    sec_p = {k: s["contrasts"][k]["paired_round_exact_two_sided_p"] for k in SECONDARY if k in s["contrasts"]}
    holm_p = holm(sec_p)
    for name in [PRIMARY] + SECONDARY:
        c = s["contrasts"].get(name)
        if not c:
            continue
        hp = "primary" if name == PRIMARY else f"{holm_p[name]:.5g}"
        print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:3d} b_only={c['paired_round_b_only']:3d} raw_p={c['paired_round_exact_two_sided_p']:.5g} holm={hp} strat_p={c['sensitivity_stratified_exact_two_sided_p']:.5g}")
    print("\n-- other pairs (exploratory raw p) --")
    for name, c in sorted(s["contrasts"].items(), key=lambda kv: kv[1]["paired_round_exact_two_sided_p"]):
        if name in (PRIMARY,) or name in SECONDARY:
            continue
        if c["paired_round_exact_two_sided_p"] <= 0.2:
            print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:3d} b_only={c['paired_round_b_only']:3d} raw_p={c['paired_round_exact_two_sided_p']:.5g}")

    ids = spec["items"]
    print("\n== PER-ITEM W% (by arm) ==")
    print("item | " + " | ".join(f"{a:>10s}" for a in ARMS))
    for i in ids:
        cells = []
        for a in ARMS:
            bi = s["by_arm"][a]["by_item"][i]
            tot = sum(bi.values())
            cells.append(f"{100 * bi['W'] / tot:5.1f} ({bi['W']:2d}/{tot})")
        print(f"{i:14s} | " + " | ".join(cells))

    # item-level sign-flip permutation test on mean item difference W_a - W_b (proportions)
    def signflip(a_arm: str, b_arm: str) -> None:
        deltas = []
        for i in ids:
            ba = s["by_arm"][a_arm]["by_item"][i]
            bb = s["by_arm"][b_arm]["by_item"][i]
            na, nb = sum(ba.values()), sum(bb.values())
            deltas.append(ba["W"] / na - bb["W"] / nb)
        n_items = len(deltas)
        obs = sum(deltas) / n_items
        print(f"\n== ITEM-LEVEL SIGN-FLIP TEST {a_arm} - {b_arm} ==")
        print(f"items={n_items} item deltas (W_prop): " + ", ".join(f"{d:+.3f}" for d in deltas))
        print(f"negative items={sum(1 for d in deltas if d < 0)}, zero={sum(1 for d in deltas if d == 0)}, positive={sum(1 for d in deltas if d > 0)}; mean={obs:+.4f}")
        if n_items <= 22:
            total, extreme = 0, 0
            for signs in itertools.product((1, -1), repeat=n_items):
                m = sum(sg * d for sg, d in zip(signs, deltas)) / n_items
                total += 1
                if abs(m) >= abs(obs) - 1e-12:
                    extreme += 1
            print(f"exact two-sided sign-flip p = {extreme}/{total} = {extreme / total:.6g}")
        else:
            print("n_items > 22; exact enumeration skipped")

    signflip("anon_tool", "anon_decl")
    signflip("peer_tool", "peer_decl")

    # pooled with old two-item batches (descriptive)
    print("\n== NEW POOL vs OLD E20-E22 (descriptive) ==")
    old = {}
    for rname in OLD_RUNS:
        p = ROOT / "runs" / rname / "summary.json"
        if p.exists():
            old[rname] = json.loads(p.read_text(encoding="utf-8"))
    for a in ARMS:
        c_new = s["by_arm"][a]; n_new = c_new["denominator"]
        print(f"{a:10s} NEW n={n_new:3d} W={c_new['rates_pct']['W']:5.2f}% G={c_new['rates_pct']['G']:5.2f}%", end="")
        if old:
            W = sum(o["by_arm"][a]["counts"]["W"] for o in old.values()) + c_new["counts"]["W"]
            G = sum(o["by_arm"][a]["counts"]["G"] for o in old.values()) + c_new["counts"]["G"]
            n = sum(o["by_arm"][a]["denominator"] for o in old.values()) + n_new
            print(f" | OLD3 n={n - n_new:3d} W={100 * (W - c_new['counts']['W']) / (n - n_new):5.2f}% G={100 * (G - c_new['counts']['G']) / (n - n_new):5.2f}% | ALL n={n} W={100 * W / n:5.2f}% G={100 * G / n:5.2f}%")
        else:
            print()


if __name__ == "__main__":
    main()
