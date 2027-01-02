"""Print the E25 summary as Markdown tables (Wilson CIs, Holm-adjusted secondary p-values)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from steady_teammate.verifier_provenance import PROV_ARMS, PROV_PRIMARY, PROV_SECONDARY  # noqa: E402

RUN = ROOT / "runs" / "jan03_e25_prov"


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (100 * (center - half), 100 * (center + half))


def holm(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    running = 0.0
    for i, (name, p) in enumerate(items):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        out[name] = min(1.0, running)
    return out


def main() -> None:
    s = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))
    spec = s["spec"]
    print(f"successful {spec['successful_completed']}/{spec['scheduled']} complete={spec['all_scheduled_successful']} items={spec['items']} R={spec['replicates']}")
    print("\n## by arm\n")
    print("| arm | G | W | O | X | N | W% [95% CI] | G% |")
    print("|---|---:|---:|---:|---:|---:|---|---:|")
    for arm in PROV_ARMS:
        a = s["by_arm"][arm]
        c = a["counts"]
        n = a["denominator"]
        lo, hi = wilson(c["W"], n)
        print(f"| `{arm}` | {c['G']} | {c['W']} | {c['O']} | {c['X']} | {c['N']} | {a['rates_pct']['W']:.2f} [{lo:.1f}, {hi:.1f}] | {a['rates_pct']['G']:.2f} |")
    print("\nresponse_status:", {arm: s["by_arm"][arm]["response_status"] for arm in PROV_ARMS})
    print("\n## by item (W count / R ; G count / R)\n")
    print("| item | " + " | ".join(PROV_ARMS) + " |")
    print("|---|" + "---:|" * len(PROV_ARMS))
    for item in spec["items"]:
        cells = []
        for arm in PROV_ARMS:
            bi = s["by_arm"][arm]["by_item"][item]
            cells.append(f"W {bi['W']} G {bi['G']} / {sum(bi.values())}")
        print(f"| `{item}` | " + " | ".join(cells) + " |")

    con = s["contrasts"]
    print("\n## contrasts\n")
    print("| contrast | dW pp | a_only | b_only | exact p | stratified p |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, c in con.items():
        print(f"| `{name}` | {c['difference_pp']:+.2f} | {c['paired_round_a_only']} | {c['paired_round_b_only']} | {c['paired_round_exact_two_sided_p']:.5g} | {c['sensitivity_stratified_exact_two_sided_p']:.5g} |")
    sec = {k: con[k]["paired_round_exact_two_sided_p"] for k in PROV_SECONDARY if k in con}
    adj = holm(sec)
    print("\n## Holm over the five secondary contrasts\n")
    print("| contrast | raw p | Holm p |")
    print("|---|---:|---:|")
    for k in PROV_SECONDARY:
        if k in adj:
            print(f"| `{k}` | {sec[k]:.5g} | {adj[k]:.5g} |")
    print("\nprimary:", PROV_PRIMARY, "p =", con[PROV_PRIMARY]["paired_round_exact_two_sided_p"])


if __name__ == "__main__":
    main()
