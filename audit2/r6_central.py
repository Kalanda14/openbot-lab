"""Step 6: the honest central case C and one-at-a-time changes. C = new book on all real CME days, CFD mid costs
(B rt 2.0 pt, ON +1.5 pt, swap 1.2 bp/night), 2 legs/day, Browne f1 cap 45, haircut h=0.7 on own sleeves AND prop B,
prop A2, spread 1.25x (Lv 5/venue, half of equity in crypto, daily rebalance, fees, liquidations) at 2026 level,
+100/mo (11 deposits), 12 calendar months. Cells: P(10k) all starts 2017-09..2025-11 | early | late | P(end<100) all."""
import sys, time; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
t0 = time.time(); X = AL.ext_index(); A2 = [(TF, (3, 1, 500), 5, 1)]
ALL = starts_between(X, "2017-09-01", "2030", 3); early = X[ALL] < "2023-01-01"; late = X[ALL] >= "2023-06-05"
PA_c = spread_on(X, 0.037); PA_b = spread_on(X, None); LQ5 = liq_days(X, 5); LQ15 = liq_days(X, 1 / 0.155)
C = dict(src="rt2", gold=0.0, costs=CFD_MID, h=0.7, firms=A2, cap=45, f=1.0, mult=1.25, liq=LQ5, spread="real", fee_x=1.0, pa=PA_c)
def run(nm, **kw):
    c = dict(C); c.update(kw)
    bk = book(c["src"], c["gold"]); tr = np.asarray(bk["tr"])
    LG = book_legs(bk, c["h"], "2leg", c["costs"]); s = day_total(book_legs(bk, 1.0, "2leg", c["costs"]))[tr].std()
    o = sim(X, LG, ALL, s, firms=c["firms"], k=min(c["h"], 1), cap=c["cap"], f=c["f"], pas=c["pa"], mult=c["mult"],
            spread=c["spread"], liq=c["liq"], fee_x=c["fee_x"], ret=True)
    hit = o["done"] | (o["W"] >= 1e4)
    print(f"| {nm} | {hit.mean():.0%} | {hit[early].mean():.0%} | {hit[late].mean():.0%} | {o['lt100']:.0%} | ${np.median(o['W']):,.0f} | {time.time()-t0:.0f}s |", flush=True)
    return hit
print(f"starts {len(ALL)} (early {early.sum()}, late {late.sum()})")
print("| case | all | 2017-09..2022 | 2023-06..2025-11 | end<100 | median end | t |\n|---|---|---|---|---|---|---|")
run("C central")
run("C, no prop", firms=[])
run("C, Tradeify at list price (fee x1.43)", fee_x=1.43)
run("C, haircut 0.5", h=0.5)
run("C, haircut 0.85", h=0.85)
run("C, no haircut (backtest edge, real spread where known)", h=1.0, pa=PA_b)
run("C, futures-level costs (no CFD extra)", src="real", costs=None)
run("C, swap-free CFD", costs=CFD_SWAPFREE)
run("C, + gold night x0.5", gold=0.5)
run("C, no spread", mult=0)
run("C, spread 2.5x (Lv 10, intraday margin bot; liq only >15% moves)", mult=2.5, liq=LQ15)
run("C, spread legacy 12x no costs (old assumption)", mult=12, spread="legacy")
