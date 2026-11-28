"""D6: bad-news exchange announcements -> post-announcement drift on the
Binance USDT-M perp (latency-tolerant, first hour skipped).

PRE-REGISTERED (written before any result was seen, 2026-11-28):
Events
- D6a Binance spot delisting: catalog-161 titles containing 'Will Delist' and
  none of Futures/Margin/Alpha/Loans/Options/Earn. Tickers = comma list of
  [A-Z0-9]{2,15} between 'Delist ' and ' on '.
- D6b Upbit investment-warning designation: titles matching '유의 ?종목 지정'
  without 해제/연장/기간. Tickers = [A-Z0-9]{2,15} in the title (minus
  KRW/BTC/USDT/ETH).
- T = announcement time. Perp must exist >= 2 days before T. Same ticker
  within 30 days of a kept event (same source) dropped.
Trade: identical engine and grid to d12_listings.run (LAG {1,4}h x HOLD
{24,72,168}h x {long, short}, 0.10%/side, real funding, delisted perp settled
at last price) = 12 variants per source, 24 total.
PRIMARY per source: SHORT, LAG 1h, HOLD 72h. Halves = median event date.
PASS = primary mean > 0 both halves and t >= 2; cost stress 0.20%/side.
"""
import json, re
import pandas as pd
import common as C
import d12_listings as L


def binance_delist():
    ev = []
    for a in json.load(open(f"{C.D}/binance_delist.json")):
        t = a["title"]
        if "Will Delist" not in t or re.search("Futures|Margin|Alpha|Loans|Options|Earn", t):
            continue
        m = re.search(r"Delist (.*?) on ", t)
        if not m:
            continue
        for tk in re.findall(r"[A-Z0-9]{2,15}", m.group(1)):
            ev.append((tk, int(a["releaseDate"]), t))
    return ev


def upbit_warn():
    ev = []
    for a in json.load(open(f"{C.D}/upbit_ann.json")):
        t = a["title"]
        if not re.search("유의 ?종목 지정", t) or re.search("해제|연장|기간", t):
            continue
        ts = int(pd.Timestamp(a["listed_at"]).tz_convert("UTC").timestamp() * 1000)
        for tk in re.findall(r"[A-Z0-9]{2,15}", t):
            if tk not in L.SKIP and not tk.isdigit():
                ev.append((tk, ts, t))
    return ev


if __name__ == "__main__":
    a = L.keep(binance_delist())
    b = L.keep(upbit_warn())
    A = L.run(a, "BINDELIST")
    B = L.run(b, "UPWARN")
    print("\ncost stress 0.20%/side:")
    L.run(a, "BINDELIST@0.2", cost=0.002)
    L.run(b, "UPWARN@0.2", cost=0.002)
    A.to_csv(f"{C.D}/d6a.csv"); B.to_csv(f"{C.D}/d6b.csv")
