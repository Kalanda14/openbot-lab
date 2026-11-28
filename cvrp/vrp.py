"""PRE-REGISTERED 2026-11-28 before results: short 7-day ATM straddle every Friday 00:00 UTC, hold to next Friday, no hedge.
Premium = 0.798*IV*sqrt(7/365)*S with IV = DVOL (30d index; 7d IV may differ - caveat). Cost = fees 2x0.03% of S
+ spread 1.5 vol pts (0.798*0.015*sqrt(T)). Return per $1 of underlying notional. Train 2021-03..2023-12, test 2024-01..
Pass: both halves mean > 0 and test Sharpe > 1."""
import json, numpy as np, pandas as pd
T = 7 / 365
for cur in ("BTC", "ETH"):
    dv = pd.Series({pd.to_datetime(r[0], unit="ms"): r[4] / 100 for r in json.load(open(f"dvol_{cur}.json"))})
    px = pd.read_csv(f"/Users/churchxelachurchxela/Projects/trendbot/data/um/{cur}USDT.csv", index_col=0, parse_dates=True).close
    px.index = px.index.normalize(); dv.index = dv.index.normalize()
    fr = [d for d in px.index if d.weekday() == 4 and d in dv.index and d + pd.Timedelta(days=7) in px.index]
    rows = []
    for d in fr:
        s0, s1, iv = px[d], px[d + pd.Timedelta(days=7)], dv[d]
        prem = 0.798 * iv * np.sqrt(T); cost = 0.0006 + 0.798 * 0.015 * np.sqrt(T)
        rows.append((d, prem - abs(s1 / s0 - 1) - cost, iv, abs(s1 / s0 - 1)))
    x = pd.DataFrame(rows, columns=["d", "r", "iv", "move"]).set_index("d")
    for lab, m in (("train", x.index < "2024"), ("test", x.index >= "2024"), ("all", x.index > "2000")):
        r = x.r[m]
        print(f"{cur} {lab}: weeks {len(r)} mean {r.mean():+.2%} Sharpe {r.mean()/r.std()*np.sqrt(52):+.2f} worst {r.min():+.1%} "
              f"win {(r>0).mean():.0%} | avg IV-implied move {(0.798*x.iv[m]*np.sqrt(T)).mean():.2%} vs real {x.move[m].mean():.2%}")
    x.to_csv(f"vrp_{cur}.csv")
