"""PRE-REGISTERED (written before any goal30k result was seen), 2026-11-28.
Fixed own-book settings from earlier best: cap 45, spread 12x, reserve 300, +100/mo, 12 months, goal $30k.
Fixed B shape for every firm: eval 3 MNQ -> funded 1 MNQ, daily take-profit $500 (Apex: its old 5->2 tp800 shape).
Cases: backtest (g.R, PA) and cautious (own book Sharpe 1.2, spread at 2026 level). Prop haircut k = 1.0 / 0.7 / 0.5.
PRIMARY metric = cautious with k=0.7. Plans (13):
 A0  Tradeify only, 10 accounts, no funded cap          (= today's 32-36% plan, NOT allowed by Tradeify terms)
 A1  Tradeify, 5 funded cap, total 10 (5 extra evals may wait)
 A2  Tradeify, 5 funded, 1 open eval at a time
 A3  Tradeify, 5 funded, 2 open evals
 A4  Tradeify, total 5
 M1  Tradeify 5f/2ev + FundedNext 5f/2ev
 M2  Tradeify 5f/1ev + FundedNext 5f/1ev
 M3  Tradeify 5f/2ev + FundedNext 5f/2ev + Apex 5f/1ev (Apex: semi-auto only)
 M4  M1 + Lucid Flex 5f/1ev
 M5  M1 with FundedNext shape 3->1 tp800 (one neighbour, to see sensitivity)
 F1  A3 at Tradeify list price (fee x 1.43 = $174)
 F2  M1 at list prices (all fees x 1.3)
 S0  no prop at all (own book + spread only)
"""
import sys, itertools; sys.path.insert(0, "goal30k")
from lib import *
S = (3, 1, 500)
PL = {"A0": dict(firms=[(TF, S, 10, 10)], tot=10), "A1": dict(firms=[(TF, S, 5, 10)], tot=10),
      "A2": dict(firms=[(TF, S, 5, 1)]), "A3": dict(firms=[(TF, S, 5, 2)]), "A4": dict(firms=[(TF, S, 5, 5)], tot=5),
      "M1": dict(firms=[(TF, S, 5, 2), (FN, S, 5, 2)]), "M2": dict(firms=[(TF, S, 5, 1), (FN, S, 5, 1)]),
      "M3": dict(firms=[(TF, S, 5, 2), (FN, S, 5, 2), (AP, (5, 2, 800), 5, 1)]),
      "M4": dict(firms=[(TF, S, 5, 2), (FN, S, 5, 2), (LU, S, 5, 1)]),
      "M5": dict(firms=[(TF, S, 5, 2), (FN, (3, 1, 800), 5, 2)]),
      "F1": dict(firms=[(TF, S, 5, 2)], fee_x=1.43), "F2": dict(firms=[(TF, S, 5, 2), (FN, S, 5, 2)], fee_x=1.3),
      "S0": dict(firms=[])}
L = ["| plan | k=1.0 bt / caut | k=0.7 bt / caut | k=0.5 bt / caut | wipe caut k0.7 | median end caut k0.7 |", "|---|---|---|---|---|---|"]
for nm, kw in PL.items():
    c = []
    for k in (1.0, 0.7, 0.5):
        a = sim(g.R, H.PA, k=k, **kw); b = sim(FWD, H.PA26, k=k, **kw); c.append((a, b))
    L.append(f"| {nm} | " + " | ".join(f"{a[0]:.0%} / {b[0]:.0%}" for a, b in c) + f" | {c[1][1][1]:.0%} | ${c[1][1][2]:,.0f} |")
    print(L[-1], flush=True)
open("goal30k/e1.md", "w").write("windows: %d (12-mo starts 2023-06..2025-11, step 3 days, heavy overlap)\n\n" % c[0][0][3] + "\n".join(L) + "\n")
