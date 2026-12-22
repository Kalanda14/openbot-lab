"""Stress test of seller.py. We pay `imp` more than the print's loser price to be first in the queue. A bet per event is capped.
'first': only the first fills up to the cap, share of each print. Also: bankroll sim from $500 with real lock-up, monthly table."""
import sys; sys.argv = ["x", "data"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from agg import *
g = np.random.default_rng(0)
def ev_table(share, cap, imp, h0=12, h1=36, lo=.95, hi=.99, skip=None):
    ev = {}
    for r in R:
        if skip and skip(r): continue
        for t, k, p, s in r["T"]:
            if h0 <= (t - r["end"]) / 3600 <= h1 and lo <= p <= hi + 1e-6:
                e = ev.setdefault(r["ev"], [0., 0., r["end"], t, 0.]); q = 1 - p + imp; risk = min(s * share * q, cap - e[0])
                if risk > 0: e[0] += risk; e[1] += risk * ((1 - r["px"][k]) / q - 1); e[4] = max(e[4], r["closed"])
    return np.array([v for v in ev.values() if v[0] > 0])
def show(nm, a):
    o = []
    for f in (a[:, 2] < CUT, a[:, 2] >= CUT):
        b = a[f]; x = b[:, 1]; m = np.array([x[g.integers(0, len(x), len(x))].sum() for _ in range(1500)]) / 215; t = np.sort(x)[::-1]
        o.append(f"risk ${b[:,0].sum()/215:5.1f}/d ROI {x.sum()/b[:,0].sum():+5.0%} profit ${x.sum()/215:+6.2f}/d CI {np.quantile(m,.025):+6.2f}..{np.quantile(m,.975):+6.2f} no-top5 {t[5:].sum()/215:+6.2f}")
    print(f"{nm:34}", " || ".join(o))
print("share/cap/price-improvement")
for share, cap in ((.02, 5), (.05, 5), (.1, 1), (.1, 2), (.1, 5), (.1, 10), (.1, 20), (.3, 5), (1, 1), (1, 5)): show(f"share {share:.0%} cap ${cap} imp 0", ev_table(share, cap, 0))
for imp in (.001, .003, .005, .01): show(f"share 10% cap $5 imp {imp}", ev_table(.1, 5, imp))
for imp in (.001, .005): show(f"share 100% cap $2 imp {imp}", ev_table(1, 2, imp))
for lo, hi in ((.95, .96), (.96, .97), (.97, .98), (.98, .99)): show(f"10% $5 imp .001 price {lo}-{hi}", ev_table(.1, 5, .001, lo=lo, hi=hi))
for a, b in ((12, 18), (18, 24), (24, 36), (36, 168)): show(f"10% $5 imp .001 hours {a}-{b}", ev_table(.1, 5, .001, a, b))
show("10% $5 imp .001 weather", ev_table(.1, 5, .001, skip=lambda r: "temperature in" not in r["q"])); show("10% $5 imp .001 non-weather", ev_table(.1, 5, .001, skip=lambda r: "temperature in" in r["q"]))
a = ev_table(.1, 5, .001); mo = collections.defaultdict(float)
for x in a: mo[f"{dt.datetime.fromtimestamp(x[2], dt.timezone.utc):%Y-%m}"] += x[1]
print("monthly $:", {k: round(v) for k, v in sorted(mo.items())}); c = np.cumsum(a[np.argsort(a[:, 3]), 1]); print("worst drawdown $", round((c - np.maximum.accumulate(c)).min()), "| biggest wins $", np.sort(a[:, 1])[::-1][:8].round())
