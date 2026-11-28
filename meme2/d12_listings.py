"""D1 + D2: exchange listing announcements for tokens that ALREADY trade on a
Binance USDT-M perp. Latency-tolerant: we never trade the first hour.

PRE-REGISTERED (written before any result was seen, 2026-11-28):

Events
- D1 Upbit: Upbit 'trade' notices whose title adds a KRW market
  (contains 'KRW' or '원화') AND ('추가' or '신규 거래지원' or '오픈' or '상장'),
  excluding titles with 유의 / 종료 / 연장 / 해제 / 연기 / 변경 / 일시.
  Tickers = [A-Z0-9]{2,15} tokens inside the title, minus KRW/BTC/USDT/ETH.
- D2 Binance spot: catalog-48 titles matching 'Binance Will List' or
  'HODLer Airdrops' or 'Launchpool', excluding any title with 'Futures'.
  Ticker = text in the first (...) that is [A-Z0-9]{2,15}.
- Event time T = announcement time (Upbit listed_at, Binance releaseDate).
- Keep only if a Binance USDT-M perp for that base (1000/1000000 prefixes
  stripped) has its first daily candle <= T - 2 days ("already trades").
- Same ticker within 30 days of a kept event of the same source -> dropped.

Trade (Binance perp, 1h klines)
- Entry = open of the first 1h candle starting >= T + LAG.
- Exit  = open of the first 1h candle starting >= entry + HOLD; if no candle
  (delisted), last close available (= settlement).
- Net long  = P1/P0 - 1 - 2*0.10% - funding paid.
  Net short = -(P1/P0 - 1) - 2*0.10% + funding, floored at -100%.
- Grid per source: LAG {1h, 4h} x HOLD {24h, 72h, 168h} x side {long, short}
  = 12 variants per source, 24 total.
- PRIMARY per source: SHORT, LAG 1h, HOLD 72h (post-spike fade).
- Halves: split at the median event date per source. PASS = primary has mean
  > 0 in BOTH halves AND t >= 2; also show neighbours (4h lag, 24h/168h hold).
- Cost stress: primary re-run at 0.20% per side.
Descriptive only (not a trade): spike = P(T+1h)/P(T) - 1.
"""
import json, re, sys
import numpy as np
import pandas as pd
import common as C

H = 3600_000
BAD_UP = ["유의", "종료", "연장", "해제", "연기", "변경", "일시"]
SKIP = {"KRW", "BTC", "USDT", "ETH", "NFT"}


def upbit_events():
    ev = []
    for a in json.load(open(f"{C.D}/upbit_ann.json")):
        t = a["title"]
        if not ("KRW" in t or "원화" in t):
            continue
        if not any(k in t for k in ("추가", "신규 거래지원", "오픈", "상장")):
            continue
        if any(k in t for k in BAD_UP):
            continue
        ts = int(pd.Timestamp(a["listed_at"]).tz_convert("UTC").timestamp() * 1000)
        for tk in re.findall(r"[A-Z0-9]{2,15}", t):
            if tk not in SKIP and not tk.isdigit():
                ev.append((tk, ts, t))
    return ev


def binance_events():
    ev = []
    for a in json.load(open(f"{C.D}/binance_ann.json")):
        t = a["title"]
        if "Futures" in t:
            continue
        if not re.search(r"Binance Will List|HODLer Airdrops|Launchpool", t):
            continue
        m = re.search(r"\(([A-Z0-9]{2,15})\)", t)
        if m:
            ev.append((m.group(1), int(a["releaseDate"]), t))
    return ev


def keep(ev):
    bm = C.base_map()
    out, last = [], {}
    for tk, ts, t in sorted(ev, key=lambda e: e[1]):
        sym = bm.get(tk)
        if not sym:
            continue
        d = C.daily(sym)
        if d is None or len(d) == 0:
            continue
        if d.index[0] > pd.Timestamp(ts, unit="ms") - pd.Timedelta(days=2):
            continue
        if tk in last and ts - last[tk] < 30 * 24 * H:
            continue
        last[tk] = ts
        out.append(dict(tk=tk, sym=sym, ts=ts, title=t))
    return out


def price_at(k, t):
    s = k[k.index >= t]
    if len(s):
        return float(s["o"].iloc[0]), int(s.index[0])
    return (float(k["c"].iloc[-1]), int(k.index[-1])) if len(k) else (np.nan, None)


def run(events, name, cost=C.COST):
    rows = []
    for e in events:
        k = C.klines_1h(e["sym"], (e["ts"] // H - 2) * H)
        if len(k) == 0:
            continue
        k.index = k.index.astype("int64")
        p_t, _ = price_at(k, (e["ts"] // H) * H)
        p_1, _ = price_at(k, e["ts"] + H)
        r = dict(e, date=pd.Timestamp(e["ts"], unit="ms"), spike=p_1 / p_t - 1)
        for lag in (1, 4):
            p0, t0 = price_at(k, e["ts"] + lag * H)
            for hold in (24, 72, 168):
                p1, t1 = price_at(k, t0 + hold * H) if t0 else (np.nan, None)
                g = p1 / p0 - 1
                fs = C.fund_sum(e["sym"], t0, t1) if t1 else 0.0
                r[f"L{lag}_{hold}"] = g - 2 * cost - fs
                r[f"S{lag}_{hold}"] = max(-g - 2 * cost + fs, -1.0)
        rows.append(r)
    df = pd.DataFrame(rows).dropna(subset=["S1_72"])
    print(f"\n=== {name}: {len(df)} events, {df.date.min()} .. {df.date.max()}")
    print(f"spike T->T+1h: mean {df.spike.mean()*100:+.2f}% median {df.spike.median()*100:+.2f}%")
    for c in [c for c in df.columns if c[:1] in "LS" and "_" in c and c[1].isdigit()]:
        print(C.fmt(f"{name} {c}", C.stats(df[c], df.date)))
    return df


if __name__ == "__main__":
    up = keep(upbit_events())
    bn = keep(binance_events())
    a = run(up, "UPBIT")
    b = run(bn, "BINSPOT")
    print("\ncost stress 0.20%/side, primary S1_72:")
    for ev, nm in ((up, "UPBIT"), (bn, "BINSPOT")):
        df = run(ev, nm + "@0.2", cost=0.002)[["date", "S1_72"]]
    a.to_csv(f"{C.D}/d1_upbit.csv"); b.to_csv(f"{C.D}/d2_binspot.csv")
