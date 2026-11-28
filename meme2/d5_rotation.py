"""D5: meme sector rotation and cross-sectional weekly effects on Binance perps.

PRE-REGISTERED (written before any result was seen, 2026-11-28):
Meme list (fixed now, before results; matched to um perps after stripping
1000/1000000 prefixes): DOGE SHIB PEPE FLOKI BONK WIF BOME MEME PEOPLE POPCAT
MEW BRETT TURBO NEIRO NEIROETH PNUT ACT GOAT MOODENG CHILLGUY FARTCOIN TRUMP
MELANIA SPX MOG BABYDOGE CAT DOGS HIPPO BAN PONKE LUCE KOMA DEGEN MYRO SLERF
BANANAS31 BROCCOLI714 BROCCOLIF3B TST MUBARAK PENGU GIGA PUMP USELESS TOSHI
WHY SATS RATS LADYS PIPPIN BUTTHOLE AIXBT ZEREBRO GRIFFAIN SWARMS VINE JELLYJELLY
Member eligible from 7 days after its first candle; delisted members are
settled at their last close (real for perps) and then leave.
Weekly rebalance at Monday 00:00 UTC (close of Sunday). Equal weight.
Costs 0.10%/side on actual turnover; real funding (longs pay, shorts receive).

Timing rules (compare vs always-basket and always-BTC, same costs/funding):
  V1 PRIMARY: hold basket if basket 28d ret > BTC 28d ret and basket 28d > 0;
     else BTC if BTC 28d > 0; else cash.
  V2: same with 14d.  V3: same with 56d.
  V4: hold basket if basket index > its 50d SMA, else cash.
Cross-sectional (dollar-neutral long/short, weekly):
  V5 meme momentum: long top third by 7d return, short bottom third (>= 6 members)
  V6 meme reversal: the opposite of V5.
  V7 all-perp reversal: perps with 7d avg qvol >= 5M; long bottom decile,
     short top decile by 7d return.
  V8 all-perp momentum: opposite of V7.
Halves: split at middle date of the test period (first week basket has >= 3
members). PASS timing: Sharpe > max(basket, BTC) Sharpe in BOTH halves and
mean > 0 in both. PASS XS: mean weekly > 0 both halves and t >= 2.
8 variants.
"""
import numpy as np
import pandas as pd
import common as C

MEMES = """DOGE SHIB PEPE FLOKI BONK WIF BOME MEME PEOPLE POPCAT MEW BRETT TURBO NEIRO
NEIROETH PNUT ACT GOAT MOODENG CHILLGUY FARTCOIN TRUMP MELANIA SPX MOG BABYDOGE CAT DOGS
HIPPO BAN PONKE LUCE KOMA DEGEN MYRO SLERF BANANAS31 BROCCOLI714 BROCCOLIF3B TST MUBARAK
PENGU GIGA PUMP USELESS TOSHI WHY SATS RATS LADYS PIPPIN BUTTHOLE AIXBT ZEREBRO GRIFFAIN
SWARMS VINE JELLYJELLY""".split()
STABLE = {"USDC", "TUSD", "BUSD", "FDUSD", "USDP", "DAI", "USDE", "BTCDOM"}


def panel(syms):
    cl, qv, fd = {}, {}, {}
    for s in syms:
        d = C.daily(s)
        if d is None or len(d) < 15:
            continue
        cl[s] = d["close"]
        qv[s] = d["qvol"]
        f = C.funding(s)
        if f is not None and len(f):
            t = pd.to_datetime(f.index.astype("int64") - 1, unit="ms").floor("D")
            fd[s] = f.groupby(t).sum()
    cl = pd.DataFrame(cl).sort_index()
    return cl, pd.DataFrame(qv).reindex(cl.index), pd.DataFrame(fd).reindex(index=cl.index, columns=cl.columns).fillna(0)


def weekly_returns(cl, fd, weights_fn, weeks):
    """weights_fn(week_start) -> Series of weights (signed). Returns weekly net returns."""
    out, prev = [], pd.Series(dtype=float)
    for a, b in zip(weeks[:-1], weeks[1:]):
        w = weights_fn(a)
        w = w[w != 0]
        # drifted previous weights vs new -> turnover
        to = (w.reindex(w.index.union(prev.index)).fillna(0) - prev.reindex(w.index.union(prev.index)).fillna(0)).abs().sum()
        r = 0.0
        if len(w):
            seg = cl.loc[a:b, w.index]
            p0 = seg.iloc[0]
            p1 = seg.ffill().iloc[-1]  # delisted -> last close
            g = (p1 / p0 - 1).fillna(0)
            g = g.clip(lower=-1) if True else g
            fsum = fd.loc[a + pd.Timedelta(days=1):b, w.index].sum()
            r = float((w * g).sum() - (w * fsum).sum())
            # short leg loss floored at -100% of its notional (already by price>=0)
            drift = w * (1 + g)
            prev = drift / max(drift.abs().sum(), 1e-9) * w.abs().sum()
        else:
            prev = pd.Series(dtype=float)
        out.append((b, r - to * C.COST))
    return pd.Series(dict(out))


def alive(cl, day, first):
    row = cl.loc[day]
    ok = row.notna() & (first <= day - pd.Timedelta(days=7))
    # dead = no price after this day
    lastv = cl.apply(lambda s: s.last_valid_index())
    return ok & (lastv > day)


def summary(name, r, mid, bench=None):
    def sh(x):
        return x.mean() / x.std() * np.sqrt(52) if x.std() > 0 else np.nan
    h1, h2 = r[r.index < mid], r[r.index >= mid]
    t = r.mean() / (r.std() / np.sqrt(len(r)))
    print(f"{name:34s} wk={len(r)} mean/wk {r.mean()*100:+.2f}% t={t:+.2f} Sh {sh(r):+.2f} | H1 mean {h1.mean()*100:+.2f}% Sh {sh(h1):+.2f} | H2 mean {h2.mean()*100:+.2f}% Sh {sh(h2):+.2f}")
    return sh(h1), sh(h2), h1.mean(), h2.mean()


def main():
    bm = C.base_map()
    memes = [bm[m] for m in MEMES if m in bm]
    print("meme perps found:", len(memes), memes)
    allsyms = [s for s in C.um_symbols() if s.endswith("USDT") and C.base_of(s) not in STABLE]
    cl, qv, fd = panel(allsyms)
    first = cl.apply(lambda s: s.first_valid_index())
    lastv = cl.apply(lambda s: s.last_valid_index())
    days = cl.index
    mons = [d for d in days if d.weekday() == 6]  # Sunday candle close = Monday 00:00
    # memes alive per week
    def members(day):
        ok = cl.loc[day, memes].notna() & (first[memes] <= day - pd.Timedelta(days=7)) & (lastv[memes] > day)
        return ok[ok].index
    start = next(d for d in mons if len(members(d)) >= 3)
    weeks = [d for d in mons if d >= start]
    mid = weeks[len(weeks) // 2]
    print("test period", start.date(), "..", weeks[-1].date(), "mid", mid.date())

    def basket_w(day):
        m = members(day)
        return pd.Series(1.0 / len(m), index=m) if len(m) else pd.Series(dtype=float)

    btc_w = lambda day: pd.Series({"BTCUSDT": 1.0})
    # basket index (weekly-rebalanced, gross) for signals
    dret = cl[memes].pct_change(fill_method=None)
    elig = pd.DataFrame({s: (days >= first[s] + pd.Timedelta(days=7)) & (days <= lastv[s]) for s in memes}, index=days)
    bidx = (1 + dret.where(elig).mean(axis=1).fillna(0)).cumprod()
    btc = cl["BTCUSDT"]

    def timing(L):
        def f(day):
            rb = bidx.loc[day] / bidx.loc[:day].iloc[-L - 1] - 1 if len(bidx.loc[:day]) > L else np.nan
            rbt = btc.loc[day] / btc.loc[:day].iloc[-L - 1] - 1
            if not np.isnan(rb) and rb > rbt and rb > 0:
                return basket_w(day)
            if rbt > 0:
                return btc_w(day)
            return pd.Series(dtype=float)
        return f

    def sma_rule(day):
        s = bidx.loc[:day]
        if len(s) > 50 and s.iloc[-1] > s.iloc[-50:].mean():
            return basket_w(day)
        return pd.Series(dtype=float)

    res = {}
    res["ALWAYS basket"] = weekly_returns(cl, fd, basket_w, weeks)
    res["ALWAYS BTC"] = weekly_returns(cl, fd, btc_w, weeks)
    res["V1 rel-mom 28d (PRIMARY)"] = weekly_returns(cl, fd, timing(28), weeks)
    res["V2 rel-mom 14d"] = weekly_returns(cl, fd, timing(14), weeks)
    res["V3 rel-mom 56d"] = weekly_returns(cl, fd, timing(56), weeks)
    res["V4 basket>SMA50"] = weekly_returns(cl, fd, sma_rule, weeks)

    def xs(pool_fn, frac, sign):
        def f(day):
            pool = pool_fn(day)
            if len(pool) < 6:
                return pd.Series(dtype=float)
            past = cl.loc[:day, pool]
            if len(past) < 8:
                return pd.Series(dtype=float)
            r7 = (past.iloc[-1] / past.iloc[-8] - 1).dropna().sort_values()
            k = max(1, int(len(r7) * frac))
            w = pd.Series(0.0, index=r7.index)
            w.iloc[-k:] = sign * 0.5 / k
            w.iloc[:k] = -sign * 0.5 / k
            return w
        return f

    def allpool(day):
        ok = cl.loc[day].notna() & (first <= day - pd.Timedelta(days=7)) & (lastv > day)
        v = qv.loc[:day].iloc[-7:].mean()
        ok = ok & (v >= 5e6)
        ok["BTCUSDT"] = False
        return ok[ok].index

    res["V5 meme XS momentum"] = weekly_returns(cl, fd, xs(members, 1 / 3, +1), weeks)
    res["V6 meme XS reversal"] = weekly_returns(cl, fd, xs(members, 1 / 3, -1), weeks)
    res["V7 all-perp XS reversal"] = weekly_returns(cl, fd, xs(allpool, 0.1, -1), weeks)
    res["V8 all-perp XS momentum"] = weekly_returns(cl, fd, xs(allpool, 0.1, +1), weeks)
    out = {k: summary(k, v, mid) for k, v in res.items()}
    pd.DataFrame(res).to_csv(f"{C.D}/d5_weekly.csv")


if __name__ == "__main__":
    main()
