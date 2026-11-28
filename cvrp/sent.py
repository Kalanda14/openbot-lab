"""PRE-REGISTERED 2026-11-28 before results.
S1 Fear&Greed contrarian (alternative.me, daily since 2018-02): long BTC spot when F&G <= 20, flat otherwise; signal at day t,
   hold day t+1 close-to-close; cost 0.1% per switch. Compare with always-long and with random same-exposure. Halves 2018-21 / 2022-26.
S2 COT Nasdaq (non-commercial net / OI, weekly): z = (net - 156w mean)/156w sd; z <= -1.5 -> long NQ next week (Tue report,
   act Fri close -> next Fri close), z >= +1.5 -> short; else flat. Use the largest-OI row per date (NQ big contract). Cost 1bp.
PASS: both halves positive AND test Sharpe beats always-long (S1) / > 0.5 (S2)."""
import json, numpy as np, pandas as pd
sh = lambda r: r.mean() / r.std() * np.sqrt(365) if r.std() > 0 else 0
f = pd.Series({pd.to_datetime(int(d["timestamp"]), unit="s").normalize(): int(d["value"]) for d in json.load(open("cvrp/fng.json"))["data"]}).sort_index()
px = pd.read_csv("/Users/churchxelachurchxela/Projects/trendbot/data/um/BTCUSDT.csv", index_col=0, parse_dates=True).close
px.index = px.index.normalize(); r = px.pct_change()
pos = (f <= 20).astype(float).reindex(r.index).ffill().shift(1).fillna(0)
s1 = pos * r - 0.001 * pos.diff().abs().fillna(0)
for lab, m in (("2018-21", r.index < "2022"), ("2022-26", r.index >= "2022")):
    m = m & (r.index >= f.index[0])
    print(f"S1 {lab}: FG<=20 Sharpe {sh(s1[m]):+.2f} ret/yr {s1[m].mean()*365:+.0%} exposure {pos[m].mean():.0%} | always-long {sh(r[m]):+.2f}")
# S2
d = pd.DataFrame(json.load(open("/Users/churchxelachurchxela/Projects/nqbot/data/cot/Nasdaq.json")))
d["t"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd); d[["L", "S", "OI"]] = d[["noncomm_positions_long_all", "noncomm_positions_short_all", "open_interest_all"]].astype(float)
d = d.sort_values("OI").groupby("t").tail(1).set_index("t").sort_index()
net = (d.L - d.S) / d.OI; z = (net - net.rolling(156, min_periods=104).mean()) / net.rolling(156, min_periods=104).std()
nq = pd.read_pickle("/Users/churchxelachurchxela/Projects/openbot-lab/dbdata/nqD.pkl")
print("nqD cols", list(nq.columns)[:8], nq.index[:1], len(nq))
# S2 on full CFTC history (NASDAQ-100 MINI, CME) + NDX index weekly (Yahoo); halves 2006-2015 / 2016-2026
c = pd.DataFrame(json.load(open("cvrp/cot_nq.json"))); c = c[c.market_and_exchange_names.str.startswith("NASDAQ-100 STOCK INDEX (MINI) - CHICAGO")]
c["t"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd); c = c.set_index("t").sort_index()
for k in ("noncomm_positions_long_all", "noncomm_positions_short_all", "open_interest_all"): c[k] = c[k].astype(float)
net = (c.noncomm_positions_long_all - c.noncomm_positions_short_all) / c.open_interest_all
z = (net - net.rolling(156, min_periods=104).mean()) / net.rolling(156, min_periods=104).std()
y = json.load(open("cvrp/ndx.json"))["chart"]["result"][0]
nd = pd.Series(y["indicators"]["quote"][0]["close"], pd.to_datetime(y["timestamp"], unit="s").normalize()).dropna()
fri = nd.resample("W-FRI").last(); wr = fri.pct_change().shift(-1)          # return of the NEXT week, from this Friday
sig = z.resample("W-FRI").last().reindex(fri.index).ffill()                 # Tuesday report known by Friday
p2 = np.where(sig <= -1.5, 1, np.where(sig >= 1.5, -1, 0)); s2 = pd.Series(p2, fri.index) * wr - 0.0001 * (p2 != 0)
s2 = s2.dropna(); shw = lambda r: r.mean() / r.std() * np.sqrt(52) if r.std() > 0 else 0
for lab, m in (("2006-15", s2.index < "2016"), ("2016-26", s2.index >= "2016")):
    x = s2[m & (s2.index >= "2006")]; e = (pd.Series(p2, fri.index).reindex(x.index) != 0)
    print(f"S2 {lab}: COT contrarian Sharpe {shw(x):+.2f} active {e.mean():.0%} weeks | when active mean {x[e].mean():+.2%}/wk n {e.sum()} | NDX long {shw(wr.reindex(x.index)):+.2f}")
