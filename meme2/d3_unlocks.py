"""D3: large token unlocks (team / investor cliffs) on Binance USDT-M perps.

PRE-REGISTERED (written before any result was seen, 2026-11-28):

Data: DefiLlama free datasets mirror. emissionsIndex.json -> per token
unlockEvents (cliff allocations by category) + protocolSlug; per-protocol
emissions/{slug} -> documentedData cumulative 'unlocked' per label and
metadata categories (labels under 'noncirculating' are excluded).
gecko_id -> ticker via CoinGecko coins/list; ticker -> Binance perp base.
(Caveat: DefiLlama schedules are today's view; unlock dates are public in
advance, so look-ahead is small.)

Event: a cliff on UTC day E with amount in categories {insiders, privateSale}
>= 1% of circulating estimate on E-1 (sum of 'unlocked' over labels not in
noncirculating). Perp must have a daily candle at E-31 and E-8; E <= last
data day - 7. Same token: events < 20 days after a kept one are dropped.

Trades (daily closes, 00:00 UTC; close of day X = price at end of X):
  W1 pre7  : SHORT close(E-8) -> close(E-1)
  W2 post7 : SHORT close(E-1) -> close(E+6)
  W3 pre30 : SHORT close(E-31) -> close(E-1)
  each raw and BTC-hedged (long BTCUSDT perp same notional) = 6 variants.
Costs 0.10%/side per leg; real funding (short receives) per leg.
PRIMARY = W1 hedged. Neighbours = thresholds 0.5% / 2% / 5% for primary.
Halves: median event date. PASS = primary mean > 0 both halves AND t >= 2.
"""
import json, os, urllib.request
import numpy as np
import pandas as pd
import common as C

DAY = 86400_000


def proto(slug):
    os.makedirs(f"{C.D}/emis", exist_ok=True)
    p = f"{C.D}/emis/{slug}.json"
    if not os.path.exists(p):
        try:
            urllib.request.urlretrieve(f"https://defillama-datasets.llama.fi/emissions/{slug}", p)
        except Exception:
            json.dump({}, open(p, "w"))
    try:
        return json.load(open(p))
    except Exception:
        return {}


def circ_series(pj):
    """daily circulating estimate (excl. noncirculating labels)."""
    import ast
    try:
        cats = pj["metadata"].get("categories") if isinstance(pj.get("metadata"), dict) else None
    except Exception:
        cats = None
    if cats is None:
        cats = pj.get("categories", {})
    if isinstance(cats, str):
        try:
            cats = ast.literal_eval(cats)
        except Exception:
            cats = {}
    nonc = set(cats.get("noncirculating", []) or [])
    cols = {}
    for lab in pj.get("documentedData", {}).get("data", []):
        if lab["label"] in nonc:
            continue
        s = pd.Series({pd.Timestamp(r["timestamp"], unit="s").normalize(): r["unlocked"] for r in lab["data"]})
        cols[lab["label"]] = s[~s.index.duplicated(keep="last")]
    if not cols:
        return None
    return pd.DataFrame(cols).sort_index().ffill().fillna(0).sum(axis=1)


def events():
    idx = json.load(open(f"{C.D}/emissionsIndex.json"))["data"]
    cg = {c["id"]: c["symbol"].upper() for c in json.load(open(f"{C.D}/cg_list.json"))}
    bm = C.base_map()
    out = []
    for r in idx:
        tk = cg.get(r.get("gecko_id") or "")
        sym = bm.get(tk) if tk else None
        if not sym or sym == "BTCUSDT" or not r.get("unlockEvents"):
            continue
        d = C.daily(sym)
        if d is None:
            continue
        if not r.get("protocolSlug"):
            continue
        pj = proto(r["protocolSlug"])
        cs = circ_series(pj) if pj else None
        if cs is None or len(cs) == 0:
            continue
        for u in r["unlockEvents"]:
            E = pd.Timestamp(u["timestamp"], unit="s").normalize()
            amt = sum(a["amount"] for a in u.get("cliffAllocations", [])
                      if a.get("category") in ("insiders", "privateSale") and a["amount"] > 0)
            if amt <= 0:
                continue
            c = cs[cs.index <= E - pd.Timedelta(days=1)]
            if len(c) == 0 or c.iloc[-1] <= 0:
                continue
            out.append(dict(sym=sym, tk=tk, E=E, frac=amt / c.iloc[-1]))
    return pd.DataFrame(out).sort_values("E")


def close(sym, day):
    d = C.daily(sym)
    if day in d.index:
        return float(d.loc[day, "close"])
    return np.nan


def trade(sym, a, b):
    """short sym from close(a) to close(b); returns raw net and BTC-hedged net."""
    p0, p1 = close(sym, a), close(sym, b)
    q0, q1 = close("BTCUSDT", a), close("BTCUSDT", b)
    t0 = int((a + pd.Timedelta(days=1)).timestamp() * 1000)
    t1 = int((b + pd.Timedelta(days=1)).timestamp() * 1000)
    if np.isnan(p0) or np.isnan(p1):
        d = C.daily(sym)
        if np.isnan(p0) or d.index[-1] < a:
            return np.nan, np.nan
        p1 = float(d["close"].iloc[-1])  # delisted: settled at last price
    s = max(-(p1 / p0 - 1) - 2 * C.COST + C.fund_sum(sym, t0, t1), -1.0)
    h = (q1 / q0 - 1) - 2 * C.COST - C.fund_sum("BTCUSDT", t0, t1)
    return s, s + h


def main():
    p = f"{C.D}/d3_events.pkl"
    ev = pd.read_pickle(p) if os.path.exists(p) else events()
    last = C.daily("BTCUSDT").index[-1]
    rows, kept = [], {}
    for thr in (0.005, 0.01, 0.02, 0.05):
        lastE = {}
        for _, e in ev[ev.frac >= thr].iterrows():
            E = e.E
            if E > last - pd.Timedelta(days=7):
                continue
            if e.tk in lastE and (E - lastE[e.tk]).days < 20:
                continue
            d = C.daily(e.sym)
            if (E - pd.Timedelta(days=31)) not in d.index or (E - pd.Timedelta(days=8)) not in d.index:
                continue
            lastE[e.tk] = E
            r = dict(thr=thr, sym=e.sym, E=E, frac=e.frac)
            for w, (a, b) in dict(W1=(-8, -1), W2=(-1, 6), W3=(-31, -1)).items():
                r[w], r[w + "h"] = trade(e.sym, E + pd.Timedelta(days=a), E + pd.Timedelta(days=b))
            rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(f"{C.D}/d3_unlocks.csv")
    m = df[df.thr == 0.01].dropna(subset=["W1"])
    print(f"events thr1%: {len(m)}  {m.E.min()} .. {m.E.max()}  tokens {m.sym.nunique()}")
    for c in ("W1", "W1h", "W2", "W2h", "W3", "W3h"):
        x = m.dropna(subset=[c])
        print(C.fmt(f"UNLOCK>=1% {c}", C.stats(x[c], x.E)))
    print("neighbours (W1h):")
    for thr in (0.005, 0.02, 0.05):
        x = df[df.thr == thr].dropna(subset=["W1h"])
        print(C.fmt(f"UNLOCK>={thr*100:g}% W1h", C.stats(x["W1h"], x.E)))


if __name__ == "__main__":
    main()
