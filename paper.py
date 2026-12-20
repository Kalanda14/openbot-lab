"""PAPER BOT (fake money) for the stacked book. Free public data only. State lives in paper/ (committed by Actions).
Book (fixed from backtest, vol target 10%): equity weights B 0.626, ON 0.388, TREND 0.036 (x notional), CARRY 3x.
 B      : Nasdaq noise-area breakout on NQ=F (Yahoo 5m), checks at :00/:30 10:00-15:30 NY, flat 15:55; jobs Friday 2x.
          sigma(k) = 14-day mean |close(k)/open - 1| at the same 5m bar. Cost 0.7 pt per round trip.
 ON     : long NQ=F from 15:55 close to next 9:30 open. Cost 0.5 bp.
 TREND  : BTC+ETH 55-day breakout, exit close < highest close since entry - 3*ATR(20), 0.1%/side (Binance daily).
 CARRY  : long Binance spot, short Hyperliquid perp (BTC+ETH): HL funding + spot-perp drift - cash (3.8%/yr).
Usage: python paper.py intraday   (every 30 min on weekdays)   |   python paper.py daily   (00:15 UTC)
Writes paper/state.json, paper/ledger.csv (date, sleeve, ret), paper/README.md (scoreboard).
"""
import json, os, sys, time, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd, requests
import challenge as CH
import day800 as D8

NY = ZoneInfo("America/New_York"); P = "paper"; os.makedirs(P, exist_ok=True)
W = dict(B=0.626, ON=0.388, TREND=0.036, CARRY=3.0, GOLD=0.2); CASH = 0.038
UA = {"User-Agent": "Mozilla/5.0"}
st = json.load(open(f"{P}/state.json")) if os.path.exists(f"{P}/state.json") else {}
now = dt.datetime.now(NY)


def ledger(date, sleeve, ret, note=""):
    new = not os.path.exists(f"{P}/ledger.csv")
    with open(f"{P}/ledger.csv", "a") as f:
        if new: f.write("date,sleeve,ret,note\n")
        f.write(f"{date},{sleeve},{ret:.6f},{note}\n")


def nq5(sym="NQ=F", interval="5m", rng="60d"):
    for k in range(4):
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}", params=dict(interval=interval, range=rng), headers=UA, timeout=30)
        if r.ok: break
        time.sleep(10)
    j = r.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]
    d = pd.DataFrame(dict(o=q["open"], c=q["close"]), index=pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(NY)).dropna()
    return d


def b_check(rth, day, s, k):
    """Price + noise band for check k (minutes since 9:30) on `day`, from bars only (replayable)."""
    today = rth[rth.index.date == day]
    bar = today[today.index <= today.index[0] + pd.Timedelta(minutes=k)]
    c = float(bar.c.iloc[-1]); hist = []
    for x in [x for x in sorted(set(rth.index.date)) if x < day][-14:]:
        g = rth[rth.index.date == x]
        at = g[g.index <= g.index[0] + pd.Timedelta(minutes=k)]
        if len(at): hist.append(abs(at.c.iloc[-1] / g.o.iloc[0] - 1))
    sg = float(np.mean(hist)) if hist else 0.01
    return c, max(s["open"], s["pc"]) * (1 + sg), min(s["open"], s["pc"]) * (1 - sg)


def b_jobs(day): return day.weekday() == 4 and day.day <= 7


def b_mark(s, c, frac, label, day):  # challenge: book B's unit P&L since the last check at the leverage in force
    u = (s["pnl"] + (s["pos"] * (c - s["e"]) if s["pos"] else 0)) / s["open"]
    if s.get("blev") and abs(u - s.get("u", 0)) > 0: CH.apply(st, "B", u - s.get("u", 0), frac, label, jobs=b_jobs(day), lev=s["blev"])
    if s.get("d8lev") and abs(u - s.get("u", 0)) > 0: D8.apply(st, "B", u - s.get("u", 0), s["d8lev"], label, jobs=b_jobs(day))
    s["u"] = u


def b_advance(rth, day, s, upto):
    """Run every :00/:30 check from 10:00 whose 5m bar is complete by minute `upto`, in order, even if the
    cron fired late or skipped (GitHub crons are often 30-120 min late; the old 25-min window lost ~90% of checks)."""
    rt = 2.0  # CFD round trip (pt)
    for k in range(30, 390, 30):
        if k <= s.get("last_k", 0) or k + 5 > upto: continue
        s["last_k"] = k; c, ub, lb = b_check(rth, day, s, k); lab = f"{9 + (30 + k) // 60}:{(30 + k) % 60:02d}"
        if s["pos"] and ((s["pos"] == 1 and c < ub) or (s["pos"] == -1 and c > lb)):
            s["pnl"] += (c - s["e"]) * s["pos"] - rt; s["pos"] = 0; s["trades"].append([lab, "exit", c])
        b_mark(s, c, k / 390, f"B {day:%m-%d} {lab}", day)
        if not s["pos"]:
            if c > ub: s["pos"], s["e"] = 1, c; s["trades"].append([lab, "long", c])
            elif c < lb: s["pos"], s["e"] = -1, c; s["trades"].append([lab, "short", c])
        live = st.get("CH", {}).get("state") == "running"
        s["blev"] = CH.lev_for(st, "B", k / 390) if (s["pos"] and live) else 0.0
        s["d8lev"] = D8.size(st, "B", 0.6 * (390 - k) / 390, b_jobs(day)) if s["pos"] else 0.0


def b_finish(rth, day, s):
    """15:55 NY: flat B, book the day, open the overnight + gold-night legs (works late, from bars)."""
    rt = 2.0; jobs = b_jobs(day)
    c = float(rth[rth.index.date == day].c.iloc[-1])
    if s["pos"]: s["pnl"] += (c - s["e"]) * s["pos"] - rt; s["trades"].append(["15:55", "flat", c]); s["pos"] = 0
    b_mark(s, c, 1.0, f"B {day:%m-%d} 15:55", day)
    r = s["pnl"] / s["open"] * (2 if jobs else 1)
    ledger(day, "B", r * W["B"], f"raw {r:+.4%} trades {len(s['trades'])}"); s["done"] = True; CH.raw(st, "B", s["pnl"] / s["open"])
    D8.start(st, day)
    prev = st.get("on_prev"); st["on_prev"] = c
    live = st.get("CH", {}).get("state") == "running"
    if prev and c < prev:  # overnight only after a down day (15:55 < previous 15:55)
        st["ON"] = dict(entry=c, date=str(day), lev=CH.lev_for(st, "ON", 1.0) if live else None, d8lev=D8.size(st, "ON", 1.0))
    try:
        gl = nq5("GLD", "5m", "5d"); gl = gl[gl.index.date == day]
        st["GOLD"] = dict(entry=float(gl.c.iloc[-1]), date=str(day), lev=CH.lev_for(st, "GOLD", 1.0) if live else None)
    except Exception as ex: print("gold entry failed", ex)


def intraday():
    if now.weekday() > 4: return
    d = nq5(); rth = d.between_time("09:30", "15:55")
    s = st.setdefault("B", {})
    if s.get("date") and s["date"] != str(now.date()) and not s.get("done"):  # an earlier day was never closed
        old = dt.date.fromisoformat(s["date"])
        if (rth.index.date == old).any():
            b_advance(rth, old, s, 390); b_finish(rth, old, s); print("closed missed day", old)
    today = rth[rth.index.date == now.date()]
    if today.empty: return
    days = sorted(set(rth.index.date))
    o = float(today.o.iloc[0])
    if s.get("date") != str(now.date()):
        prev = [x for x in days if x < now.date()]
        pc = float(rth[rth.index.date == prev[-1]].c.iloc[-1]) if prev else o
        if abs(pc / o - 1) > 0.08: pc = o  # only a contract-roll glitch, not a real gap
        s.clear(); s.update(date=str(now.date()), open=o, pc=pc, pos=0, e=0.0, pnl=0.0, done=False, trades=[], u=0.0, blev=0.0, last_k=0)
        CH.new_day(st, now.date())
        if "ON" in st and st["ON"].get("entry"):  # close overnight at today's 03:30 ET (plan: 15:55 -> 03:30)
            on = st.pop("ON"); x = d[(d.index.date == now.date()) & (d.index.time >= dt.time(3, 30))]
            px = float(x.o.iloc[0]) if len(x) else o
            r = px / on["entry"] - 1 - 2.5 / on["entry"]  # ~2.5 NQ pt CFD round trip
            ledger(now.date(), "ON", r * W["ON"], f"raw {r:+.4%} exit {px}"); CH.raw(st, "ON", r)
            if on.get("lev") is not None: CH.apply(st, "ON", r, 0.0, f"night {on['date']}", lev=on["lev"])
            D8.apply(st, "ON", r, on.get("d8lev"), f"night {on['date']}")
        if "GOLD" in st and st["GOLD"].get("entry"):  # gold night: GLD 15:55 -> today's 09:30 open
            gd = st.pop("GOLD")
            try:
                gl = nq5("GLD", "5m", "5d"); gt = gl[gl.index.date == now.date()]
                if len(gt):
                    r = float(gt.o.iloc[0]) / gd["entry"] - 1 - 0.00015
                    ledger(now.date(), "GOLD", r * W["GOLD"], f"raw {r:+.4%}")
                    if gd.get("lev") is not None: CH.apply(st, "GOLD", r, 0.0, f"night {gd['date']}", lev=gd["lev"])
            except Exception as ex: print("gold settle failed", ex)
    if s["done"]: return
    mins = now.hour * 60 + now.minute - 570
    b_advance(rth, now.date(), s, mins)
    if mins >= 385: b_finish(rth, now.date(), s)


def kl(sym, n=120):
    r = requests.get("https://data-api.binance.vision/api/v3/klines", params=dict(symbol=sym, interval="1d", limit=n), timeout=30).json()
    d = pd.DataFrame(r).iloc[:, :5].astype(float); d.index = pd.to_datetime(d[0], unit="ms"); d.columns = ["t", "o", "h", "l", "c"]
    return d.iloc[:-1]  # completed days only


def hl(body):
    return requests.post("https://api.hyperliquid.xyz/info", json=body, timeout=30).json()


def daily():
    y = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).date()
    if st.get("daily_done") == str(y): return
    tr, car = [], []
    for sym, coin in (("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")):
        d = kl(sym); c, h, l = d.c, d.h, d.l
        atr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1).rolling(20).mean()
        hi55 = c.rolling(55).max().shift(1)
        t = st.setdefault("TREND", {}).setdefault(sym, dict(pos=0, best=0.0))
        ret = t["pos"] * (c.iloc[-1] / c.iloc[-2] - 1)  # position held over yesterday
        newpos = t["pos"]
        if t["pos"] == 0 and c.iloc[-1] > hi55.iloc[-1]: newpos, t["best"] = 1, c.iloc[-1]
        elif t["pos"] == 1:
            t["best"] = max(t["best"], c.iloc[-1])
            if c.iloc[-1] < t["best"] - 3 * atr.iloc[-1]: newpos = 0
        ret -= abs(newpos - t["pos"]) * 0.001; t["pos"] = newpos; tr.append(ret)
        t0 = int(dt.datetime.combine(y, dt.time(), dt.timezone.utc).timestamp() * 1000)
        fr = sum(float(x["fundingRate"]) for x in hl({"type": "fundingHistory", "coin": coin, "startTime": t0, "endTime": t0 + 86400000}))
        cd = hl({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1d", "startTime": t0 - 86400000, "endTime": t0 + 86400000}})
        hc = {int(x["t"]): float(x["c"]) for x in cd}
        a, b = hc.get(t0 - 86400000), hc.get(t0)  # closes of the day before and of yesterday
        drift = (c.iloc[-1] / c.iloc[-2] - 1) - (b / a - 1) if a and b else 0.0
        car.append(fr + drift - CASH / 365)
    ledger(y, "TREND", float(np.mean(tr)) * W["TREND"], f"pos BTC {st['TREND']['BTCUSDT']['pos']} ETH {st['TREND']['ETHUSDT']['pos']}")
    CH.raw(st, "TREND", float(np.mean(tr)))
    if float(np.mean(tr)) != 0: CH.apply(st, "TREND", float(np.mean(tr)), 0.0, f"crypto {y}")
    try:
        nd = nq5("NQ=F", "1d", "6mo"); CH.maybe_start(st, y, [float(x) for x in nd.c.values[:-1]])  # completed days only
    except Exception as ex: print("start-rule check failed", ex)
    ledger(y, "CARRY", float(np.mean(car)) * W["CARRY"], f"raw {np.mean(car):+.5%}")
    st["daily_done"] = str(y)


def board():
    if not os.path.exists(f"{P}/ledger.csv"):
        open(f"{P}/README.md", "w").write("# Paper bot scoreboard (fake money)\n\nno ledger rows yet\n" + "\n".join(CH.board_lines(st) + D8.board_lines(st)) + "\n"); return
    L = pd.read_csv(f"{P}/ledger.csv", parse_dates=["date"])
    by = L.pivot_table(index="date", columns="sleeve", values="ret", aggfunc="sum").fillna(0)
    book = by.sum(axis=1); eq = (1 + book).cumprod()
    sh = book.mean() / book.std() * np.sqrt(252) if len(book) > 5 and book.std() > 0 else float("nan")
    lines = ["# Paper bot scoreboard (fake money, started 2026-11-27)\n",
             f"days: {len(book)} | book return: {eq.iloc[-1] - 1:+.2%} | Sharpe so far: {sh:+.2f} (needs months to mean anything)\n",
             "| sleeve | total return contribution | days |", "|---|---|---|"]
    for c in by: lines.append(f"| {c} | {by[c].sum():+.3%} | {(by[c] != 0).sum()} |")
    lines += CH.board_lines(st) + D8.board_lines(st)
    lines.append("\nlast 10 ledger rows:\n\n```\n" + L.tail(10).to_string(index=False) + "\n```")
    open(f"{P}/README.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    {"intraday": intraday, "daily": daily}[sys.argv[1]]()
    json.dump(st, open(f"{P}/state.json", "w"), indent=1, default=str)
    board()
