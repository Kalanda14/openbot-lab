"""Pre-registered (rules written before any result): Binance USDT-M 1m klines, BTC+ETH.
imb_t = sum_{last 15 min}(2*taker_buy - vol) / sum(vol). z = imb / rolling 1-day std (lagged). Enter at close of minute t
when |z| >= 2, direction = sign(z) (follow flow) - and report the opposite too. Hold H in (5,15,30) min, non-overlapping
(skip signals while in a trade). Cost 9 bp round trip. Train 2024, test 2025-01..2026-10. Pass = both net > 0 and test t > 2.
"""
import glob, zipfile, io, numpy as np, pandas as pd
cols = "ot o h l c v ct qv n tbv tbq ig".split()
def load(sym):
    out = []
    for f in sorted(glob.glob(f"raw/{sym}-1m-*.zip")):
        z = zipfile.ZipFile(f); b = z.read(z.namelist()[0])
        d = pd.read_csv(io.BytesIO(b), header=None, names=cols)
        if not str(d.ot.iloc[0]).isdigit(): d = d.iloc[1:]
        out.append(d[["ot", "c", "v", "tbv"]].astype(float))
    d = pd.concat(out); d.index = pd.to_datetime(d.ot, unit="ms"); return d[~d.index.duplicated()].sort_index()
for sym in ("BTCUSDT", "ETHUSDT"):
    d = load(sym)
    f = (2 * d.tbv - d.v).rolling(15).sum() / d.v.rolling(15).sum()
    z = f / f.rolling(1440).std().shift(1)
    c = d.c.values; zs = z.values; idx = d.index
    for H in (5, 15, 30):
        tr = []; i = 1440; n = len(c)
        while i < n - H:
            if abs(zs[i]) >= 2:
                tr.append((idx[i], np.sign(zs[i]) * (c[i + H] / c[i] - 1) * 1e4)); i += H
            else: i += 1
        t = pd.DataFrame(tr, columns=["t", "g"]).set_index("t").g
        for lab, m in (("train24", t.index < "2025"), ("test25-26", t.index >= "2025")):
            x = t[m]; net = x - 9; neto = -x - 9
            print(f"{sym} H{H:2d} {lab}: n {len(x):6d} gross {x.mean():+.2f}bp follow-net {net.mean():+.2f} (t {net.mean()/net.std()*np.sqrt(len(x)):+.1f}) | fade-net {neto.mean():+.2f}")
