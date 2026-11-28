"""Diagnostics of the new book: weights, sleeve Sharpe by period, realized vol vs sizing sigma, old vs new in 2023-06+."""
import sys; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
X = AL.ext_index()
for nm, bk, costs in (("new real-cost", book("real"), None), ("new CFD mid", book("rt2"), CFD_MID)):
    LG = book_legs(bk, 1.0, "2leg", costs); dt = day_total(LG); tr = np.asarray(bk["tr"])
    print(nm, "weights", bk["w"], "sigma train %.5f" % dt[tr].std())
    for a, b in (("2017-09", "2020-03"), ("2020-03", "2022"), ("2022", "2023-06"), ("2023-06", "2027")):
        m = (X >= a) & (X < b)
        sl = {c: sh(bk["P"][c][m]) for c in ("B", "ON", "TREND")}
        print(f"  {a}..{b}: book Sharpe {sh(dt[m]):.2f} vol {dt[m].std():.5f} | " + " ".join(f"{c} {v:.2f}" for c, v in sl.items()))
s4 = pd.Series(g.R, g.S.index)
print("old stack4 book 2023-06+: Sharpe %.2f vol %.5f" % (sh(s4["2023-06":]), s4["2023-06":].std()))
nb = pd.Series(day_total(book_legs(book("real"), 1.0, "daily")), X)
j = pd.concat([s4, nb], axis=1, keys=["old", "new"]).dropna()["2023-06":]
print("corr old/new 2023-06+ %.2f" % j.corr().iloc[0, 1])
