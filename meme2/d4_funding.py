"""D4: extreme funding as a price signal on Binance USDT-M alt/meme perps,
BTC-hedged (not funding carry: we bet on the price move, funding is a cost/
income line).

PRE-REGISTERED (written before any result was seen, 2026-11-28):
Universe: all 923 um perps (incl. delisted) except BTCUSDT and symbols whose
base is a stablecoin (USDC, TUSD, BUSD, FDUSD, USDP, DAI, USDE). Day d needs
quote volume >= 2M USDT on day d.
Signal at close of day d (00:00 UTC d+1): f8 = (sum of funding settlements in
the last 24h) / 3   (per-8h equivalent; works for 1h/4h/8h intervals).
  NEG side: f8 <= -THR -> LONG perp (crowded shorts; we receive funding).
  POS side: f8 >= +THR -> SHORT perp (crowded longs; we receive funding).
  THR in {0.05%, 0.10%, 0.20%}; HOLD in {1, 3, 7} days -> 18 variants.
Every trade hedged with the opposite BTCUSDT perp position, same notional.
Entry = close d, exit = close d+HOLD (if delisted earlier: last close =
settlement). Costs 0.10%/side on both legs; real funding on both legs.
Non-overlapping per symbol (no new entry while in a trade on that symbol).
PRIMARY: NEG, THR 0.10%, HOLD 3d. Halves: median trade date.
PASS = mean > 0 in both halves and t >= 2 (t on per-trade returns; note
trades cluster in time, so also report the daily-portfolio version of the
primary: equal weight across open trades, Sharpe by half).
"""
import numpy as np
import pandas as pd
import common as C

STABLE = {"USDC", "TUSD", "BUSD", "FDUSD", "USDP", "DAI", "USDE", "BTCDOM"}


def daily_f8(sym):
    f = C.funding(sym)
    if f is None or len(f) == 0:
        return None
    t = pd.to_datetime(f.index.astype("int64") - 1, unit="ms").floor("D")  # settlement at 00:00 belongs to prior day
    return f.groupby(t).sum() / 3.0


def main():
    btc = C.daily("BTCUSDT")["close"]
    bf = daily_f8("BTCUSDT") * 3  # daily BTC funding sum
    trades = []
    for sym in C.um_symbols():
        if sym == "BTCUSDT" or not sym.endswith("USDT") or C.base_of(sym) in STABLE:
            continue
        d = C.daily(sym)
        f8 = daily_f8(sym)
        if d is None or f8 is None or len(d) < 10:
            continue
        df = d[["close", "qvol"]].join(f8.rename("f8"), how="left").join(btc.rename("btc"), how="left")
        df["fd"] = df["f8"].fillna(0) * 3
        df["bfd"] = bf.reindex(df.index).fillna(0)
        idx = df.index
        c, q, f, bc = df.close.values, df.qvol.values, df.f8.values, df.btc.values
        fd, bfd = df.fd.values, df.bfd.values
        for side in ("NEG", "POS"):
            for thr in (0.0005, 0.001, 0.002):
                for hold in (1, 3, 7):
                    busy = -1
                    for i in range(len(df) - 1):
                        if i <= busy or np.isnan(f[i]) or q[i] < 2e6:
                            continue
                        if not ((side == "NEG" and f[i] <= -thr) or (side == "POS" and f[i] >= thr)):
                            continue
                        j = min(i + hold, len(df) - 1)
                        g = c[j] / c[i] - 1
                        fs = fd[i + 1:j + 1].sum()
                        gb = bc[j] / bc[i] - 1 if not np.isnan(bc[i]) and not np.isnan(bc[j]) else 0.0
                        fb = bfd[i + 1:j + 1].sum()
                        if side == "NEG":
                            r = g - fs - 2 * C.COST + (-gb + fb - 2 * C.COST)
                        else:
                            r = max(-g + fs - 2 * C.COST, -1.0) + (gb - fb - 2 * C.COST)
                        trades.append((side, thr, hold, sym, idx[i], idx[j], r))
                        busy = j
    T = pd.DataFrame(trades, columns=["side", "thr", "hold", "sym", "d0", "d1", "r"])
    T.to_csv(f"{C.D}/d4_trades.csv")
    print(f"period {T.d0.min()} .. {T.d0.max()}")
    for (side, thr, hold), g in T.groupby(["side", "thr", "hold"]):
        print(C.fmt(f"{side} thr{thr*100:.2f}% hold{hold}", C.stats(g.r, g.d0)))
    g = T[(T.side == "NEG") & (T.thr == 0.001) & (T.hold == 3)]
    # daily portfolio: spread each trade's return evenly over its days
    rows = []
    for _, t in g.iterrows():
        days = pd.date_range(t.d0 + pd.Timedelta(days=1), t.d1)
        for dd in days:
            rows.append((dd, t.r / len(days)))
    P = pd.DataFrame(rows, columns=["d", "r"]).groupby("d").r.mean()
    full = pd.Series(0.0, index=pd.date_range(P.index.min(), P.index.max())).add(P, fill_value=0)
    mid = g.d0.sort_values().iloc[len(g) // 2]
    for nm, s in (("all", full), ("H1", full[full.index < mid]), ("H2", full[full.index >= mid])):
        print(f"PRIMARY daily-portfolio {nm}: Sharpe {s.mean()/s.std()*np.sqrt(365):+.2f}  days {len(s)}  sum {s.sum()*100:+.1f}%")


if __name__ == "__main__":
    main()
