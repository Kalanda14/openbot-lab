"""Step 3 (PRE-REGISTERED before running, 2026-11-28): rebuild the 12-month sim on ALL real CME days (Jan included,
2017-09+ starts possible) with the newer book, and use ONE coherent haircut h for every edge (own B, ON, TREND, GOLD
and prop B: mean x h of its full-sample mean). Spread fixed at the honest 1.25x (daily rebalance) unless stated.
Rows (cells = P(10k) h=1.0 / h=0.7 / h=0.5 for start periods 2017-09..2022 | 2023-06..2025-11):
 a) stack4-equivalent: book N, daily legs, cap 45, f 1, sigma = train std (2020-03..21) - framework change only
 b) + 2 legs/day (re-size before night and before B)
 c) + 30-min legs (B every 30 min, band 0.25)
 d) + CFD mid costs (B rt 2.0 pt, ON extra 1.5 pt, re-size costs, swap 1.2 bp/night); d2 swap-free
 e) + gold night x0.5 (the paper-bot setting)
 f) d without vol management
Prop A2 (Tradeify 3->1 tp500, max 5 funded, 1 eval), reserve 300, +100/mo, 11 deposits, goal 10k, 12 calendar months.
"""
import sys, time; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
t0 = time.time()
A2 = [(TF, (3, 1, 500), 5, 1)]
X = AL.ext_index()
E = starts_between(X, "2017-09-01", "2023-01-01", 4); L_ = starts_between(X, "2023-06-05", "2030", 3)
PA_bt = spread_on(X, None); PA_c = spread_on(X, 0.037); LQ5 = liq_days(X, 5)
bkN = book("real"); bkR = book("rt2")
tr = np.asarray(bkN["tr"])
def sig_of(LG): return day_total(LG)[tr].std()
def row(nm, bk, mode, costs=None, band=0.0, mult=1.25, hs=(1.0, 0.7, 0.5), **kw):
    cells = []
    for hc in hs:
        LG = book_legs(bk, hc, mode, costs)
        s = sig_of(book_legs(bk, 1.0, mode, costs))
        pa = PA_bt if hc == 1.0 else PA_c
        for st in (E, L_):
            o = sim(X, LG, st, s, firms=A2, k=min(hc, 1.0), mode="cal", cap=45, band=band, pas=pa, mult=mult, spread="real", liq=LQ5, **kw)
            cells.append(o)
    dt = day_total(book_legs(bk, 1.0, mode, costs))
    print(f"| {nm} | " + " | ".join(f"{cells[2*q]['p']:.0%} / {cells[2*q+1]['p']:.0%}" for q in range(len(hs))) +
          f" | {sh(dt[X >= '2017-09']):.2f} | {time.time()-t0:.0f}s |", flush=True)
print(f"starts early {len(E)}, late {len(L_)}")
print("| row | h=1.0 early / late | h=0.7 | h=0.5 | book Sharpe 2017-09+ (h=1) | t |\n|---|---|---|---|---|---|")
row("a daily legs", bkN, "daily")
row("b 2 legs/day", bkN, "2leg")
row("c 30-min legs, band .25", bkN, "30min", band=0.25)
row("d c + CFD mid costs", bkR, "30min", CFD_MID, band=0.25)
row("d2 c + CFD swap-free", bkR, "30min", CFD_SWAPFREE, band=0.25)
row("e d + gold x0.5", book("rt2", 0.5), "30min", CFD_MID, band=0.25)
row("f d without vol management", book("rt2", 0, False), "30min", CFD_MID, band=0.25)
