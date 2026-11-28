"""Daily portfolio of D3 unlock shorts (PRIMARY W1h and side cell W3h), thr 1%. Each trade: notional w per position
(fixed fraction of equity at entry), daily P&L = -(coin daily ret) + (BTC daily ret); the trade's cost+funding residual
(net from d3_unlocks.csv minus price-only P&L) spread evenly over its days. Output daily returns -> data/d3_daily_{W}.csv"""
import sys, numpy as np, pandas as pd, common as C
W = sys.argv[1]; w = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
a_off, b_off = {"W1h": (8, 1), "W3h": (31, 1)}[W]
ev = pd.read_csv(f"{C.D}/d3_unlocks.csv", parse_dates=["E"]); ev = ev[(ev.thr == 0.01) & ev[W].notna()]
btc = C.daily("BTCUSDT")["close"]
days = pd.date_range("2020-06-01", btc.index[-1]); pnl = pd.Series(0.0, days); gross = pd.Series(0.0, days)
for _, e in ev.iterrows():
    a, b = e.E - pd.Timedelta(days=a_off), e.E - pd.Timedelta(days=b_off)
    c = C.daily(e.sym)["close"].reindex(pd.date_range(a, b)).ffill()
    q = btc.reindex(pd.date_range(a, b)).ffill()
    if c.isna().iloc[0]: continue
    dr = (-(c.pct_change()) + q.pct_change()).iloc[1:].fillna(0)
    price_only = (-(c.iloc[-1] / c.iloc[0] - 1)) + (q.iloc[-1] / q.iloc[0] - 1)
    resid = (e[W] - price_only) / len(dr)
    pnl.loc[dr.index] += w * (dr.values + resid); gross.loc[dr.index] += 2 * w
r = pnl[pnl.index >= ev.E.min() - pd.Timedelta(days=a_off)]
r.to_csv(f"{C.D}/d3_daily_{W}.csv")
sh = lambda x: x.mean() / x.std() * np.sqrt(365)
m = (1 + r).resample("ME").prod() - 1
print(f"{W} w{w}: days {len(r)} Sharpe {sh(r):.2f} | <2025-07 {sh(r[:'2025-06']):.2f} >=2025-07 {sh(r['2025-07':]):.2f} | CAGR {(1+r).prod()**(365/len(r))-1:+.0%} "
      f"maxDD {((1+r).cumprod()/(1+r).cumprod().cummax()-1).min():.0%} worst day {r.min():+.1%} | avg gross {gross[r.index].mean():.2f} max {gross.max():.1f} | months+ {(m>0).mean():.0%}")
for y, g in r.groupby(r.index.year): print(f"  {y} Sharpe {sh(g):+.2f} ret {(1+g).prod()-1:+.0%}")
