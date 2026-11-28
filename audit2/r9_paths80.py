"""What makes P(goal) >= 80% mathematically possible? Audited central case C (lib3/r6), one lever at a time:
monthly deposit, horizon (months), goal size, and best ACHIEVABLE costs (swap-free CFD). No retuning of the plan."""
import sys, time; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
import lib3
from lib3 import *
M = {"m": 12}
def windows(ix, starts, mode="cal", nrows=252, every=21):
    starts = np.asarray(starts); mo = M["m"]
    ends = np.array([ix.searchsorted(ix[s] + pd.DateOffset(months=mo)) for s in starts]); n = ends - starts
    dm = np.zeros((len(starts), n.max()), bool)
    for k, s in enumerate(starts):
        for j in range(1, mo):
            p = ix.searchsorted(ix[s] + pd.DateOffset(months=j)) - s
            if p < n[k]: dm[k, p] = True
    rem = np.cumsum(dm[:, ::-1], axis=1)[:, ::-1] - dm; return n, dm, rem
lib3.windows = windows
X = AL.ext_index(); A2 = [(TF, (3, 1, 500), 5, 1)]
PA_c = spread_on(X, 0.037); LQ5 = liq_days(X, 5)
def run(nm, months=12, dep=100., G=1e4, costs=CFD_MID, gold=0.0):
    M["m"] = months
    ok = (X[np.arange(len(X))] + pd.DateOffset(months=months)) <= X[-1]
    ALL = np.arange(0, len(X), 3); ALL = ALL[ok[ALL] & (X[ALL] >= "2017-09-01")]
    bk = book("rt2" if costs is not None else "real", gold); tr = np.asarray(bk["tr"])
    LG = book_legs(bk, 0.7, "2leg", costs); s = day_total(book_legs(bk, 1.0, "2leg", costs))[tr].std()
    o = sim(X, LG, ALL, s, firms=A2, k=0.7, G=G, dep=dep, cap=45, f=1.0, pas=PA_c, mult=1.25, spread="real", liq=LQ5, ret=True)
    hit = o["done"] | (o["W"] >= G)
    print(f"| {nm} | {hit.mean():.0%} | {o['lt100']:.0%} | ${np.median(o['W']):,.0f} | n {len(ALL)} |", flush=True)
print("| case | P(goal) | end<100 | median end | windows |\n|---|---|---|---|---|")
for c, cn in ((CFD_MID, "CFD mid"), (CFD_SWAPFREE, "swap-free")):
    for G in (3000., 4000., 5000., 7500., 10000.): run(f"{cn}: goal ${G:,.0f} 12 mo +100", G=G, costs=c)
    for dep in (200., 300., 500., 800.): run(f"{cn}: $10k 12 mo +{dep:.0f}/mo", dep=dep, costs=c)
    for mo in (15, 18, 24, 30): run(f"{cn}: $10k {mo} mo +100", months=mo, costs=c)
