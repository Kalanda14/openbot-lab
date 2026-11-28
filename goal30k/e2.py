"""PRE-REGISTERED 2026-11-28 after e1 (e1 showed: with prop haircut 0.7, prop accounts LOWER cautious odds).
(a) own-book only (S0) grid: cap 30/45/60/100 x spread 5/8/12 -> all 12 cells reported, goal 30k 12 mo.
(b) max goal at 80%: goals 5k..30k, 12 mo, plans S0 (cap45 spread12) and A2 (Tradeify 5 funded, 1 eval), k 1.0 and 0.7.
(c) months to 80% for 30k: 12..24 mo, same plans, cautious k 0.7 (long windows = very few, overlapping).
"""
import sys; sys.path.insert(0, "goal30k")
from lib import *
S = (3, 1, 500); A2 = [(TF, S, 5, 1)]
print("## (a) S0 grid, goal 30k 12 mo: bt / caut / wipe caut")
for cap in (30, 45, 60, 100):
    print(f"cap {cap}: " + "  ".join(f"x{m}: {a[0]:.0%}/{b[0]:.0%}/{b[1]:.0%}" for m in (5, 8, 12)
          for a, b in [(sim(g.R, H.PA, [], mult=m, cap=cap), sim(FWD, H.PA26, [], mult=m, cap=cap))]), flush=True)
print("## (b) goal ladder 12 mo: bt / caut")
for G in (5000., 7500., 10000., 12500., 15000., 20000., 30000.):
    row = [f"{G:,.0f}"]
    for nm, fi in (("S0", []), ("A2", A2)):
        for k in ((1.0,) if nm == "S0" else (1.0, 0.7)):
            a = sim(g.R, H.PA, fi, k=k, G=G); b = sim(FWD, H.PA26, fi, k=k, G=G)
            row.append(f"{nm} k{k}: {a[0]:.0%}/{b[0]:.0%} (wipe {b[1]:.0%})")
    print(" | ".join(row), flush=True)
print("## (c) 30k by months, caut k0.7: S0 / A2 (windows)")
for mo in (12, 15, 18, 21, 24):
    a = sim(FWD, H.PA26, [], days=21 * mo); b = sim(FWD, H.PA26, A2, k=0.7, days=21 * mo)
    c = sim(g.R, H.PA, A2, k=0.7, days=21 * mo)
    print(f"{mo} mo: S0 caut {a[0]:.0%} | A2 caut {b[0]:.0%} | A2 bt k0.7 {c[0]:.0%} | wipe {b[1]:.0%} | n {a[3]}", flush=True)
