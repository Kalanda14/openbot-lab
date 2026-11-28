"""Shared helpers for meme2 tests: cached Binance USDT-M data, costs, stats.

Data rules (same for every test):
- Prices: Binance USDT-M perp. Daily closes from trendbot/data/um (923 perps incl.
  delisted). Hourly klines fetched per event window from fapi (works for delisted
  symbols; after delisting the price is flat = settlement price, so a delisted
  perp is settled at its last price, which is how Binance settles it).
- Funding: full history per symbol from fapi /fundingRate, cached in data/fund/.
  Long pays rate, short receives rate, summed over settlements inside the hold.
- Cost: COST per side (default 0.10%) on every leg, incl. BTC hedge legs.
"""
import json, os, time, urllib.request
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
UM = os.path.expanduser("~/Projects/trendbot/data/um")
COST = 0.001
UA = {"User-Agent": "Mozilla/5.0 research-script"}


def get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:
            if "400" in str(e):
                return None
            time.sleep(2 + 4 * i)
    return None


def um_symbols():
    return sorted(f[:-4] for f in os.listdir(UM) if f.endswith(".csv"))


_daily = {}


def daily(sym):
    if sym not in _daily:
        p = f"{UM}/{sym}.csv"
        if not os.path.exists(p):
            _daily[sym] = None
        else:
            df = pd.read_csv(p, parse_dates=["time"]).set_index("time")
            _daily[sym] = df[~df.index.duplicated()].sort_index()
    return _daily[sym]


def base_of(sym):
    b = sym[:-4] if sym.endswith("USDT") else sym
    for pre in ("1000000", "1000"):
        if b.startswith(pre) and len(b) > len(pre):
            return b[len(pre):]
    return b


def base_map():
    m = {}
    for s in um_symbols():
        if s.endswith("USDT"):
            m.setdefault(base_of(s), s)
    return m


def funding(sym):
    """Full funding history (UTC ms -> rate), cached."""
    os.makedirs(f"{D}/fund", exist_ok=True)
    p = f"{D}/fund/{sym}.csv"
    if os.path.exists(p):
        return pd.read_csv(p, index_col=0).iloc[:, 0]
    rows, start = [], 1567296000000  # 2019-09-01
    while True:
        j = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&limit=1000&startTime={start}")
        time.sleep(0.65)
        if not j:
            break
        rows += [(int(r["fundingTime"]), float(r["fundingRate"])) for r in j]
        if len(j) < 1000:
            break
        start = int(j[-1]["fundingTime"]) + 1
    s = pd.Series(dict(rows), name="rate", dtype=float).sort_index()
    s.to_csv(p)
    return s


def fund_sum(sym, t0_ms, t1_ms):
    f = funding(sym)
    if f is None or len(f) == 0:
        return 0.0
    return float(f[(f.index > t0_ms) & (f.index <= t1_ms)].sum())


def klines_1h(sym, start_ms, n=1500):
    os.makedirs(f"{D}/k1h", exist_ok=True)
    p = f"{D}/k1h/{sym}_{start_ms}.csv"
    if os.path.exists(p):
        return pd.read_csv(p, index_col=0)
    j = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1h&limit={n}&startTime={start_ms}")
    time.sleep(0.3)
    if not j:
        df = pd.DataFrame(columns=["o", "h", "l", "c", "qv"])
    else:
        df = pd.DataFrame([(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])) for r in j],
                          columns=["t", "o", "h", "l", "c", "qv"]).set_index("t")
    df.to_csv(p)
    return df


def stats(x, dates=None, split=None):
    """x: per-trade net returns. Halves split by date (median date if split None)."""
    x = np.asarray(x, float)
    out = {"n": len(x)}
    if len(x) == 0:
        return out
    out.update(mean=x.mean(), med=float(np.median(x)), win=(x > 0).mean(),
               t=x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan)
    if dates is not None:
        d = pd.to_datetime(pd.Series(dates)).values
        sp = np.datetime64(split) if split is not None else np.sort(d)[len(d) // 2]
        a, b = x[d < sp], x[d >= sp]
        out.update(h1=a.mean() if len(a) else np.nan, n1=len(a), h2=b.mean() if len(b) else np.nan, n2=len(b),
                   split=str(sp)[:10])
    return out


def fmt(name, s):
    if s.get("n", 0) == 0:
        return f"{name:38s} n=0"
    r = f"{name:38s} n={s['n']:4d} mean={s['mean']*100:+7.2f}% med={s['med']*100:+7.2f}% win={s['win']*100:4.0f}% t={s['t']:+5.2f}"
    if "h1" in s:
        r += f" | H1 {s['h1']*100:+6.2f}% (n{s['n1']}) H2 {s['h2']*100:+6.2f}% (n{s['n2']}) split {s['split']}"
    return r
