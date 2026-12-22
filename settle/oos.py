"""OUT-OF-SAMPLE test of the seller lead, PRE-REGISTERED 2026-12-22 BEFORE any pre-2025-10 data was downloaded.
Data: markets with deadlines 2023-01-01..2025-09-30 (lead was found on 2025-10..2026-11). Nothing is tuned here.
Both use the loser side, prints at 0.95-0.99 for the winner side, 12-36h past the deadline, max $5 per event, no maker fee.
 A SHARE: 10% of each real print, paying 0.001 more than the print (same as seller2 '10% $5 imp .001').
 B QUEUE: per market, rest one bid at the first print's loser price; 500 shares are ahead of us; only later prints at that price
   or worse eat the queue, then fill us. Never re-priced.
PASS = A and B both have profit > 0 with event-bootstrap 90% CI above 0. Otherwise the lead is not confirmed.
usage: oos.py DIR"""
import sys, json, glob, datetime as dt, collections, numpy as np
def load(d):
    R = {}
    for f in glob.glob(d + "/**/*.jsonl", recursive=True):
        for l in open(f): r = json.loads(l); R[r["id"]] = r
    return list(R.values())
def A(R, share=.1, cap=5., imp=.001):
    ev = {}
    for r in R:
        for t, k, p, s in r["T"]:
            if 12 <= (t - r["end"]) / 3600 <= 36 and .95 <= p <= .99 + 1e-6:
                e = ev.setdefault(r["ev"], [0., 0., r["end"], t]); q = 1 - p + imp; c = min(s * share * q, cap - e[0])
                if c > 0: e[0] += c; e[1] += c * ((1 - r["px"][k]) / q - 1)
    return ev
def B(R, ahead=500., cap=5.):
    ev = {}
    for r in R:
        z = [x for x in r["T"] if 12 <= (x[0] - r["end"]) / 3600 <= 36]; f = next((i for i, x in enumerate(z) if .95 <= x[2] <= .99 + 1e-6), None)
        if f is None: continue
        k0, q, a = z[f][1], 1 - z[f][2], ahead
        for t, k, p, s in z[f+1:]:
            if k != k0 or 1 - p > q + 1e-6: continue
            d = min(a, s); a -= d; s -= d
            if s > 0:
                e = ev.setdefault(r["ev"], [0., 0., r["end"], t]); c = min(s * q, cap - e[0])
                if c > 0: e[0] += c; e[1] += c * ((1 - r["px"][k]) / q - 1)
    return ev
def show(nm, ev):
    a = np.array([v for v in ev.values() if v[0] > 0])
    if len(a) < 5: print(nm, "only", len(a), "events"); return
    a = a[np.argsort(a[:, 3])]; x, c = a[:, 1], a[:, 0]; g = np.random.default_rng(0); m = np.array([x[g.integers(0, len(x), len(x))].sum() for _ in range(3000)]); days = max(1, (a[-1, 2] - a[0, 2]) / 86400)
    e = np.r_[0, np.cumsum(x)]; t = np.sort(x)[::-1]
    print(f"{nm:26} events {len(a):5d} risk ${c.sum():7.0f} profit ${x.sum():+7.0f} (${x.sum()/days:+.2f}/day) ROI {x.sum()/c.sum():+.0%}  90% CI ${np.quantile(m,.05):+.0f}..${np.quantile(m,.95):+.0f}  win {np.mean(x>0):.1%}  no top5 ${t[5:].sum():+.0f}  worst drop ${(e-np.maximum.accumulate(e)).min():.0f}")
if __name__ == "__main__":
    R = load(sys.argv[1]); print(len(R), "markets")
    for nm, f in (("A share 10%", A), ("B queue 500", B)):
        show(nm, f(R))
        for y in sorted({dt.datetime.fromtimestamp(r["end"], dt.timezone.utc).year for r in R}): show(f"   {nm} {y}", f([r for r in R if dt.datetime.fromtimestamp(r["end"], dt.timezone.utc).year == y]))
    print("descriptive only:"); show("B queue 0", B(R, 0.)); show("B queue 2000", B(R, 2000.)); show("A imp .005", A(R, imp=.005))
