"""FAST5: big 5-second spikes on Binance USDT-M perps (meme + majors). PRE-REGISTERED 2026-12-22 before any result.
Data: real trades (data.binance.vision futures/um daily aggTrades), one day every 7 days.
TRAIN = 2024 days, TEST = 2025-01..2026-11 days.
Bars: 5-s last trade price. Move m = log return over the last W bars (W=1 -> 5 s, W=3 -> 15 s).
sigma = std of 5-s returns over the previous 1 h (720 bars, needs >=360), scaled by sqrt(W).
EVENT: |m| >= k*sigma (k = 5, 8, 12) AND |m| >= 0.20% (move must be big vs costs).
Direction: FADE (bet on snap-back) or FOLLOW. Hold H = 15 / 60 / 300 s.
Fills: entry = first real trade >= 1 s after the bar ends (latency); exit = first trade >= entry + H.
Cost 14 bps round trip (taker 5 bps/side + 2 bps/side slippage). One open trade per rule (no overlap).
36 rules per coin. Selection: best rule per coin on TRAIN only; PASS on TEST = mean net>0, day-cluster
bootstrap CI low>0, both TEST halves>0. Also reported: whole-grid count of TEST passes vs 5% chance."""
import sys, io, json, zipfile, urllib.request, numpy as np, pandas as pd
SYM, YEAR = sys.argv[1], int(sys.argv[2])
COST = 0.0014
start = {2024: "2024-01-03", 2025: "2025-01-01", 2026: "2026-01-07"}[YEAR]
end = {2024: "2024-12-31", 2025: "2025-12-31", 2026: "2026-11-30"}[YEAR]
days = [d.strftime("%Y-%m-%d") for d in pd.date_range(start, end, freq="7D")]
if len(sys.argv) > 3: days = days[: int(sys.argv[3])]
RULES = [(W, k, d, H) for W in (1, 3) for k in (5, 8, 12) for d in ("fade", "follow") for H in (15, 60, 300)]
out = {f"W{W}_k{k}_{d}_H{H}": {} for W, k, d, H in RULES}; gross = {key: {} for key in out}

def load(day):
    u = f"https://data.binance.vision/data/futures/um/daily/aggTrades/{SYM}/{SYM}-aggTrades-{day}.zip"
    try: raw = urllib.request.urlopen(u, timeout=300).read()
    except Exception as e: print(day, "no file", e, flush=True); return None
    z = zipfile.ZipFile(io.BytesIO(raw)); f = z.open(z.namelist()[0])
    head = f.readline().decode(); f = z.open(z.namelist()[0])
    hdr = 0 if head[0].isalpha() else None
    x = pd.read_csv(f, header=hdr, usecols=[1, 5], names=None if hdr == 0 else range(7), dtype={1: "float64", 5: "int64"} if hdr is None else None)
    x.columns = ["p", "t"]
    t = x.t.values; t = t // 1000 if t[0] > 1e14 else t  # microsecond files (2025+) -> ms
    return t.astype(np.int64), x.p.values.astype(np.float64)

for day in days:
    r = load(day)
    if r is None: continue
    t, p = r; s = t // 1000; s0 = s[0]
    idx = np.unique(s, return_index=False)
    last = pd.Series(p).groupby(s).last()
    sec = last.reindex(np.arange(s0, s[-1] + 1)).ffill()
    p5 = sec.values[4::5]; T5 = (sec.index.values[4::5] + 1) * 1000  # bar end, ms
    r5 = np.diff(np.log(p5), prepend=np.nan)
    sig = pd.Series(r5).rolling(720, min_periods=360).std().shift(1).values
    for W, k, d, H in RULES:
        m = np.log(p5) - np.log(np.roll(p5, W)); m[:W] = np.nan
        ev = np.where((np.abs(m) >= k * sig * np.sqrt(W)) & (np.abs(m) >= 0.002))[0]
        key = f"W{W}_k{k}_{d}_H{H}"; busy = 0; nets = []
        for i in ev:
            if T5[i] < busy: continue
            j = np.searchsorted(t, T5[i] + 1000)
            if j >= len(t): break
            jx = np.searchsorted(t, t[j] + H * 1000)
            if jx >= len(t): break
            dirn = -np.sign(m[i]) if d == "fade" else np.sign(m[i])
            g = dirn * (p[jx] / p[j] - 1); nets.append(g); busy = t[jx]
        if nets:
            g = np.array(nets); out[key][day] = [len(g), float((g - COST).sum()), float(((g - COST) ** 2).sum())]
    print(day, len(t), "trades;", {k: v[day][0] for k, v in out.items() if day in v and k.startswith("W1_k8_fade")}, flush=True)
json.dump(out, open(f"res_{SYM}_{YEAR}.json", "w"))
