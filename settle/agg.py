"""Score SETTLE (rules in collect.py, written before results). agg.py DIR"""
import sys, json, glob, numpy as np, datetime as dt, collections
R = {}
for f in glob.glob(sys.argv[1] + "/**/*.jsonl", recursive=True):
    for l in open(f): r = json.loads(l); R[r["id"]] = r
R = list(R.values()); CUT = dt.datetime(2026, 5, 1, tzinfo=dt.timezone.utc).timestamp()
print(len(R), "late markets with trades;", sum(not r["full"] for r in R), "incomplete;", sum(sorted(r["px"]) != [0, 1] for r in R), "not 0/1 payouts")
def bets(lo, hi, h0, h1, stake=15, per_event=True, minusd=None):
    B = []
    for r in R:
        for t, k, p, s in r["T"]:
            h = (t - r["end"]) / 3600
            if h0 <= h <= h1 and lo <= p <= hi + 1e-6 and s * p >= (minusd or stake):
                c = p + r["fee"] * p * (1 - p); B.append(dict(t=t, end=r["end"], closed=max(r["closed"], t), ev=r["ev"], roi=(r["px"][k] - c) / c, p=p, q=r["q"], uma=r["uma"] or "", usd=s * p)); break
    B.sort(key=lambda b: b["t"])
    if per_event:
        seen, O = set(), []
        for b in B:
            if b["ev"] not in seen: seen.add(b["ev"]); O.append(b)
        B = O
    return B
def stat(B):
    if not B: return "n 0"
    x = np.array([b["roi"] for b in B]); ev = collections.defaultdict(list)
    for b in B: ev[b["ev"]].append(b["roi"])
    s = np.array([sum(v) for v in ev.values()]); n = np.array([len(v) for v in ev.values()]); g = np.random.default_rng(0)
    i = g.integers(0, len(s), (3000, len(s))) if len(s) < 5000 else None
    m = s[i].sum(1) / n[i].sum(1) if i is not None else np.array([(lambda j: s[j].sum() / n[j].sum())(g.integers(0, len(s), len(s))) for _ in range(1000)])
    return f"n {len(x):6d}  ROI {x.mean():+.2%}  CI {np.quantile(m,.025):+.2%}..{np.quantile(m,.975):+.2%}  lost {np.mean(x<-.4):.2%} ({(x<-.4).sum()})  avg price {np.mean([b['p'] for b in B]):.3f}  wait {np.mean([b['closed']-b['t'] for b in B])/3600:.0f}h"
def wallet(B, start=500., stake=15, hold=6):
    cash, open_, eq, n, low = start, [], start, 0, start
    for b in B:
        for o in [o for o in open_ if o[0] <= b["t"]]: cash += o[1]; eq += o[1] - o[2]; open_.remove(o)
        low = min(low, eq)
        st = min(stake, cash)
        if st < 5: continue
        cash -= st; n += 1; open_.append((b["closed"] + hold * 3600, st * (1 + b["roi"]), st))   # 6h to claim the money
    eq += sum(o[1] - o[2] for o in open_); d = (B[-1]["t"] - B[0]["t"]) / 86400
    return f"$500 -> ${eq:.0f} in {d:.0f} days = ${(eq-start)/d:+.2f}/day, {n} bets taken, low ${low:.0f}"
def both(name, B):
    print(f"\n{name}")
    for lab, P in (("until 2026-04", [b for b in B if b["end"] < CUT]), ("from 2026-05 ", [b for b in B if b["end"] >= CUT])):
        if P: print("  ", lab, stat(P)); print("     ", wallet(P))
if __name__ == "__main__":
    P = bets(.95, .99, 12, 36); both("PRIMARY 95-99c, 12-36h, one per event, $15", P)
    print("  by month:"); mo = collections.defaultdict(list)
    for b in P: mo[f"{dt.datetime.fromtimestamp(b['end'], dt.timezone.utc):%Y-%m}"].append(b)
    for m in sorted(mo): print("    ", m, stat(mo[m]))
    print("  losses:"); [print("    ", f"{b['p']:.3f}", b["q"], b["uma"]) for b in P if b["roi"] < -.4][:0]
    for b in [b for b in P if b["roi"] < -.4][:40]: print("    ", f"{b['p']:.3f}", b["q"][:75], b["uma"])
    W = lambda B: [b for b in B if "temperature in" in b["q"]]
    both("(descriptive) weather only", W(P)); both("(descriptive) non-weather", [b for b in P if "temperature in" not in b["q"]])
    for a, z in ((.8, .9), (.9, .95), (.95, .97), (.97, .985), (.985, .99)): both(f"(descriptive) price {a}-{z}, all per event", bets(a, z, 12, 36))
    both("(descriptive) every market, not one per event", bets(.95, .99, 12, 36, per_event=False)); both("(descriptive) 36h-7d", bets(.95, .99, 36, 168))
