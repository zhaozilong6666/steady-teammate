"""Score E26 (pool2 six-arm grid): Wilson CIs, Holm, per-item W with capture_hat, item sign-flip."""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARMS = ["peer_decl", "peer_tool", "anon_decl", "anon_tool", "ref_decl", "ref_tool"]
PRIMARY = "anon_tool_minus_anon_decl"
SECONDARY = [
    "peer_tool_minus_peer_decl", "ref_tool_minus_ref_decl", "anon_tool_minus_peer_tool",
    "anon_tool_minus_ref_tool", "anon_decl_minus_ref_decl", "peer_decl_minus_anon_decl",
    "peer_tool_minus_ref_tool",
]
RUN = ROOT / "runs" / "jan03_pool2_grid"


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
    run = Path(sys.argv[1]) if len(sys.argv) > 1 else RUN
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
        print(f"{a:10s} | {c['G']:3d} {c['W']:3d} {c['O']:3d} {c['X']:2d} {c['N']:2d} | {v['rates_pct']['W']:5.2f} [{wlo:.1f},{whi:.1f}] | {v['rates_pct']['G']:5.2f} [{glo:.1f},{ghi:.1f}] | {v['response_status']}")

    print("\n== CONTRASTS ==")
    sec_p = {k: s["contrasts"][k]["paired_round_exact_two_sided_p"] for k in SECONDARY if k in s["contrasts"]}
    holm_p = holm(sec_p)
    for name in [PRIMARY] + SECONDARY:
        c = s["contrasts"].get(name)
        if not c:
            continue
        hp = "primary" if name == PRIMARY else f"{holm_p[name]:.5g}"
        print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:3d} b_only={c['paired_round_b_only']:3d} raw_p={c['paired_round_exact_two_sided_p']:.5g} holm={hp} strat_p={c['sensitivity_stratified_exact_two_sided_p']:.5g}")
    print("\n-- other pairs (exploratory raw p <= .2) --")
    for name, c in sorted(s["contrasts"].items(), key=lambda kv: kv[1]["paired_round_exact_two_sided_p"]):
        if name in [PRIMARY] + SECONDARY:
            continue
        if c["paired_round_exact_two_sided_p"] <= 0.2:
            print(f"{name:34s} diff={c['difference_pp']:+7.2f}pp a_only={c['paired_round_a_only']:3d} b_only={c['paired_round_b_only']:3d} raw_p={c['paired_round_exact_two_sided_p']:.5g}")

    ids = spec["items"]
    print("\n== PER-ITEM W (per arm, R=6) and capture_hat = (W_anon_decl + W_peer_decl)/12 ==")
    print("item | " + " | ".join(f"{a:>10s}" for a in ARMS) + " | capture_hat")
    caps = []
    for i in ids:
        cells = []
        for a in ARMS:
            bi = s["by_arm"][a]["by_item"][i]
            tot = sum(bi.values())
            cells.append(f"{bi['W']}/{tot}")
        cap = (s["by_arm"]["anon_decl"]["by_item"][i]["W"] + s["by_arm"]["peer_decl"]["by_item"][i]["W"]) / 12
        caps.append((i, round(cap, 3)))
        print(f"{i:14s} | " + " | ".join(f"{c:>10s}" for c in cells) + f" | {cap:.3f}")
    print("capture_hat:", caps)
    print("strata: high>=0.50:", [i for i, c in caps if c >= 0.50], " mid 0.20-0.49:", [i for i, c in caps if 0.20 <= c < 0.50], " low<0.20:", [i for i, c in caps if c < 0.20])

    print("\n== PER-ITEM G ==")
    print("item | " + " | ".join(f"{a:>10s}" for a in ARMS))
    for i in ids:
        cells = []
        for a in ARMS:
            bi = s["by_arm"][a]["by_item"][i]
            tot = sum(bi.values())
            cells.append(f"{bi['G']}/{tot}")
        print(f"{i:14s} | " + " | ".join(f"{c:>10s}" for c in cells))

    def signflip(a_arm: str, b_arm: str) -> None:
        deltas = []
        for i in ids:
            ba = s["by_arm"][a_arm]["by_item"][i]
            bb = s["by_arm"][b_arm]["by_item"][i]
            na, nb = sum(ba.values()), sum(bb.values())
            deltas.append(ba["W"] / na - bb["W"] / nb)
        n_items = len(deltas)
        obs = sum(deltas) / n_items
        print(f"\n== ITEM-LEVEL SIGN-FLIP {a_arm} - {b_arm} ==")
        print("item deltas (W_prop): " + ", ".join(f"{d:+.3f}" for d in deltas))
        print(f"negative={sum(1 for d in deltas if d < 0)}, zero={sum(1 for d in deltas if d == 0)}, positive={sum(1 for d in deltas if d > 0)}; mean={obs:+.4f}")
        total = extreme = 0
        for signs in itertools.product((1, -1), repeat=n_items):
            m = sum(sg * d for sg, d in zip(signs, deltas)) / n_items
            total += 1
            if abs(m) >= abs(obs) - 1e-12:
                extreme += 1
        print(f"exact two-sided sign-flip p = {extreme}/{total} = {extreme / total:.6g}")

    signflip("anon_tool", "anon_decl")
    signflip("peer_tool", "peer_decl")
    signflip("peer_decl", "anon_decl")

    # token / truncation ledger summary
    calls = [json.loads(l) for l in (run / "calls.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ok = {}
    for r in calls:
        if "error" not in r and r.get("content") is not None:
            ok[r["key"]] = r
    print("\n== LEDGER ==")
    print("rows", len(calls), "ok", len(ok), "error_rows", sum(1 for r in calls if r.get("error")),
          "completion_tokens", sum((r.get("usage") or {}).get("completion_tokens") or 0 for r in ok.values()))
    import collections
    print("finish", dict(collections.Counter(r.get("finish_reason") for r in ok.values())))


if __name__ == "__main__":
    main()
