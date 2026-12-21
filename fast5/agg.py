"""Aggregate fast5 results: per coin, pick best TRAIN rule (2024) and judge on TEST (2025-26). Whole-grid pass count too."""
import json, glob, numpy as np, collections
rng = np.random.default_rng(0); R = collections.defaultdict(lambda: collections.defaultdict(dict))
for f in glob.glob("res/**/res_*.json", recursive=True):
    sym, yr = f.split("res_")[-1][:-5].rsplit("_", 1)
    for k, v in json.load(open(f)).items(): R[sym][k].update(v)
def stats(v, lo, hi):
    d = {day: x for day, x in v.items() if lo <= day <= hi}
    if not d: return None
    n = sum(x[0] for x in d.values()); s = sum(x[1] for x in d.values())
    if n == 0: return None
    days = sorted(d); a = np.array([d[x][1] for x in days]); b = np.array([d[x][0] for x in days])
    bs = [a[i].sum() / max(b[i].sum(), 1) for i in (rng.integers(0, len(a), len(a)) for _ in range(1000))]
    h = len(days) // 2
    return dict(n=n, mean=s / n, ci=np.percentile(bs, 2.5), h1=a[:h].sum() / max(b[:h].sum(), 1), h2=a[h:].sum() / max(b[h:].sum(), 1), perday=n / len(days), nd=len(days))
lines = ["| coin | TRAIN pick | train n | train bps | TEST n | TEST bps/trade | CI low | halves | trades/day | verdict |", "|---|---|---|---|---|---|---|---|---|---|"]
grid_pass = grid_n = 0
for sym in sorted(R):
    tr = {k: stats(v, "2024", "2024-12-31") for k, v in R[sym].items()}
    te = {k: stats(v, "2025", "2026-12-31") for k, v in R[sym].items()}
    for k, s in te.items():
        if s and s["n"] >= 30: grid_n += 1; grid_pass += s["mean"] > 0 and s["ci"] > 0 and s["h1"] > 0 and s["h2"] > 0
    ok_tr = {k: s for k, s in tr.items() if s and s["n"] >= 30}
    if not ok_tr: lines.append(f"| {sym} | no 2024 data | | | | | | | | |"); continue
    k = max(ok_tr, key=lambda x: ok_tr[x]["mean"]); a, b = ok_tr[k], te.get(k)
    if not b: lines.append(f"| {sym} | {k} | {a['n']} | {a['mean']*1e4:+.1f} | 0 | | | | | no test |"); continue
    ok = b["mean"] > 0 and b["ci"] > 0 and b["h1"] > 0 and b["h2"] > 0 and b["n"] >= 30
    lines.append(f"| {sym} | {k} | {a['n']} | {a['mean']*1e4:+.1f} | {b['n']} | {b['mean']*1e4:+.1f} | {b['ci']*1e4:+.1f} | {b['h1']*1e4:+.1f}/{b['h2']*1e4:+.1f} | {b['perday']:.1f} | {'PASS' if ok else 'fail'} |")
lines.append(f"\nWhole grid TEST: {grid_pass} of {grid_n} rule-coin cells pass (chance alone ~{0.05*grid_n:.0f} at most).")
# best gross by coin (how far from costs)
open("REPORT_table.md", "w").write("\n".join(lines)); print("\n".join(lines))
