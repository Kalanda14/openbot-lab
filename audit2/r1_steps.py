"""Step 1: bug / modelling fixes inside the OLD framework (stack4 book, daily sizing, A2 k0.7, G 10k, windows 2023-06+).
Each fix alone and cumulative. Cells: backtest / cautious."""
import sys; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
ix = g.S.index; A2 = [(TF, (3, 1, 500), 5, 1)]
s0 = int(ix.searchsorted(pd.Timestamp("2023-06-05")))
win = np.arange(len(ix)) >= s0
FWD_in = g.R - g.R[win].mean() + 1.2 * g.R[win].std() / np.sqrt(252)   # Sharpe 1.2 INSIDE the windows used
print(f"stack4 rows per year: {g.S.groupby(g.S.index.year).size().to_dict()}")
print(f"book Sharpe in windows: backtest {sh(g.R[win]):.2f} | old cautious FWD {sh(G3.FWD[win]):.2f} | fixed cautious {sh(FWD_in[win]):.2f}")
BASE = dict(firms=A2, k=0.7, mode="rows", legacy_weff=True, mult=12, cap=45, cont_after_wipe=False)
def run(nm, caut=G3.FWD, **kw):
    a = dict(BASE); a.update(kw)
    st = starts_between(ix, "2023-06-05", "2030", 3, a["mode"])
    b = sim(ix, daily_leg(g.R), st, g.sig_tr, pas=H.PA, **a); c = sim(ix, daily_leg(caut), st, g.sig_tr, pas=H.PA26, **a)
    print(f"| {nm} | {b['p']:.0%} | {c['p']:.0%} | {c['lt100']:.0%} | {b['n']} |", flush=True)
print("| step | backtest | cautious | cautious <100 | windows |\n|---|---|---|---|---|")
run("0 reproduce goal30k")
run("1 alone: W_eff counts deposits exactly (was +1 deposit on day 0, 21, 42..)", legacy_weff=False)
run("2 alone: 12 calendar months (stack4 has ~233 rows/yr, 252 rows = 13 months)", mode="cal", legacy_weff=False)
run("3 alone: cautious = Sharpe 1.2 inside windows (old shift gave 1.45 there)", caut=FWD_in)
run("4 alone: deposits continue after a wipe", cont_after_wipe=True)
run("1+2+3", caut=FWD_in, mode="cal", legacy_weff=False)
run("1+2+3+4", caut=FWD_in, mode="cal", legacy_weff=False, cont_after_wipe=True)
