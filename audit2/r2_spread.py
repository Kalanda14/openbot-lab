"""Step 2: funding spread realism (old framework + fixes 1-3). Spread return = per unit notional on EACH leg.
Capital: the same EUR cannot sit at the CFD broker AND as margin on Binance AND on Hyperliquid. With a share c of
equity in crypto (c/2 per venue) and per-venue leverage Lv, the max spread multiple is m = Lv * c / 2.
Costs: re-size notional when it drifts >25% from m*W (W moves +-20%/day under deadline leverage), taker ~0.035%/leg
-> 0.07% per unit notional changed; liquidation: day where BTC or ETH moved > 1/Lv - 0.5% from open -> lose 1.5% of
that coin's notional + re-entry fee."""
import sys; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
ix = g.S.index; A2 = [(TF, (3, 1, 500), 5, 1)]
s0 = int(ix.searchsorted(pd.Timestamp("2023-06-05"))); win = np.arange(len(ix)) >= s0
FWD_in = g.R - g.R[win].mean() + 1.2 * g.R[win].std() / np.sqrt(252)
st = starts_between(ix, "2023-06-05", "2030", 3, "cal")
B0 = dict(firms=A2, k=0.7, mode="cal", cap=45)
for Lv in (5, 10, 24): print(f"liquidation days per year at {Lv}x per venue (BTC+ETH events, 2023-06+): {liq_days(ix, Lv)[win].sum() / (win.sum() / 233):.1f}")
print("| spread model | backtest | cautious | caut <100 |\n|---|---|---|---|")
def run(nm, **kw):
    a = dict(B0); a.update(kw)
    b = sim(ix, daily_leg(g.R), st, g.sig_tr, pas=H.PA, **a); c = sim(ix, daily_leg(FWD_in), st, g.sig_tr, pas=H.PA26, **a)
    print(f"| {nm} | {b['p']:.0%} | {c['p']:.0%} | {c['lt100']:.0%} |", flush=True)
run("legacy 12x (no costs, no capital split)", mult=12)
run("12x + re-size fees (band 25%), no liquidations", mult=12, spread="real")
run("12x + fees + liquidation at 24x/venue (needs c=1: no money left for CFD)", mult=12, spread="real", liq=liq_days(ix, 24))
run("5x (Lv 10, c=1.0) + fees + liq", mult=5, spread="real", liq=liq_days(ix, 10))
run("2.5x (Lv 10, c=0.5, intraday margin bot) + fees + liq", mult=2.5, spread="real", liq=liq_days(ix, 10))
run("1.25x (Lv 5, c=0.5, daily rebalance) + fees + liq", mult=1.25, spread="real", liq=liq_days(ix, 5))
run("no spread", mult=0)
