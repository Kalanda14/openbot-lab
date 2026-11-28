"""audit2 lib3: 12-month goal simulator (own book + prop + funding spread), vectorised over start days.
Generalises goal30k/lib.sim so each modelling choice can be switched on/off and measured:
- any day index + any 'legs' per day (1 daily leg = old behaviour; 2 legs night/day; 30-min legs from audit/lib.make)
- windows: 'rows' (old: 252 rows, deposit every 21 rows, old W_eff off-by-one optional) or 'cal' (12 calendar months,
  deposit on 1st trading day of each new month = 11 deposits, remaining deposits counted exactly)
- Browne deadline sizing on W_eff = W + remaining deposits; cap; f; sigma; band (keep size if change <= band, held legs)
- goal lock: once W >= G - remaining deposits we stop trading (deposits alone finish the goal)
- prop accounts per start with goal30k rules (propsim.step); fees / payouts / activations booked once into W
- spread sleeve: 'legacy' = W *= 1 + mult*pas (no costs, no capital split); 'real' = fixed $ notional, band re-sizing
  with taker fee on both legs, liquidation penalty on days with a big crypto move vs per-venue leverage.
Read-only use of project files. Run with /usr/local/bin/python3 from ~/Projects/openbot-lab.
"""
import sys, os, io, contextlib, importlib.util
LAB = "/Users/churchxelachurchxela/Projects/openbot-lab"
sys.path.insert(0, LAB); os.chdir(LAB)


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m; sp.loader.exec_module(m); return m


with contextlib.redirect_stdout(io.StringIO()):
    import numpy as np, pandas as pd
    sys.path.insert(0, LAB + "/audit")
    AL = _load("auditlib", LAB + "/audit/lib.py")     # audit lib (build / make / ext_index)
    G3 = _load("g30lib", LAB + "/goal30k/lib.py")      # goal30k lib (tables, FWD, firm names)
    sys.path.pop(0)
g, h, H, P = G3.g, G3.h, G3.H, G3.P
from statistics import NormalDist
_ppf = np.vectorize(NormalDist().inv_cdf)
pdf = lambda z: np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
TF, FN, AP = G3.TF, G3.FN, G3.AP
sh = lambda x: x.mean() / x.std() * np.sqrt(252)

# ---------------------------------------------------------------- spread on any index
_pa = pd.read_csv(f"{LAB}/dbdata/perparb.csv", index_col=0, parse_dates=True).PERPARB


def spread_on(ix, level=None, seed=0):
    """Funding spread per trading day on index ix. Days before 2023-06 (no HL data): residuals resampled from the real
    series, mean = `level` (/yr). level=None -> real series where it exists (pre-2023 filled at 2026 level)."""
    gi = np.clip(ix.searchsorted(_pa.index), 0, len(ix) - 1)
    x = (1 + _pa).groupby(ix[gi]).prod().sub(1).reindex(ix)
    have = x.notna().values & (ix >= "2023-06-02")
    v = x.fillna(0).values.copy()
    res = v[have] - v[have].mean()
    rng = np.random.default_rng(seed)
    lv = 0.037 if level is None else level
    fill = lv / 252 + rng.choice(res, size=(~have).sum())
    if level is None: v[~have] = fill
    else: v[have] = res + lv / 252; v[~have] = fill
    return v


def liq_days(ix, Lv, mm=0.005):
    """Per trading day: number of coins (BTC, ETH) whose intraday adverse move from the daily open exceeded the
    per-venue liquidation distance 1/Lv - mm (either leg can be the losing one). Calendar days mapped to trading days."""
    out = np.zeros(len(ix))
    if Lv is None: return out
    for c in ("BTC", "ETH"):
        d = pd.read_csv(f"/Users/churchxelachurchxela/Projects/trendbot/data/um/{c}USDT.csv")
        d.index = pd.to_datetime(d.time, unit="ms") if d.time.dtype != object else pd.to_datetime(d.time)
        mv = np.maximum(d.high / d.open - 1, 1 - d.low / d.open)
        ev = (mv > 1 / Lv - mm).astype(float)
        gi = np.clip(ix.searchsorted(ev.index), 0, len(ix) - 1)
        out += ev.groupby(ix[gi]).sum().reindex(ix).fillna(0).values
    return out


# ---------------------------------------------------------------- legs
def collapse(LG, groups):
    """Merge legs into groups (list of lists of leg indices). Returns legs with r, w (worst), up (best), fixc."""
    out = []
    for gidx, gl in enumerate(groups):
        n = len(LG[0]["r"]); cum = np.zeros(n); w = np.zeros(n); up = np.zeros(n); fx = np.zeros(n)
        for j in gl:
            l = LG[j]; w = np.minimum(w, cum + np.minimum(l["w"], 0)); up = np.maximum(up, cum + l["up"]); cum = cum + l["r"]
            fx = fx + l.get("fixc", 0)
        out.append(dict(r=cum, w=np.minimum(w, cum), up=np.maximum(up, cum), held=np.zeros(n, bool), fixc=fx, grp=gidx, rc=0.0))
    return out


def daily_leg(R, W=None):
    R = np.asarray(R, float); W = np.minimum(R, 0) if W is None else W
    return [dict(r=R, w=W, up=np.maximum(R, 0), held=np.zeros(len(R), bool), fixc=np.zeros(len(R)), grp=0, rc=0.0)]


def add_costs(LG, px_on, cost_b=0.25, cost_on=0.25, on_extra_pt=0.0, swap=0.0, swap_leg=4):
    """Attach per-leg cost arrays to audit make() legs: fixc (per 1x lev when traded) and rc (re-size cost per unit
    of lev change, book units)."""
    for l in LG:
        n = len(l["r"]); fx = np.zeros(n)
        if l["on"] and l["j"] == 0: fx = fx + np.where(l["c"] > 0, on_extra_pt / l["px"] * l["c"], 0)
        if l["on"] and l["j"] == swap_leg: fx = fx + np.where(l["c"] > 0, swap * l["c"], 0)
        l["fixc"] = fx
        l["rc"] = (cost_on if l["on"] else cost_b) / l["px"] * l["c"]
    return LG


# ---------------------------------------------------------------- windows
def windows(ix, starts, mode="cal", nrows=252, every=21):
    """Returns n_s (rows per window), depmask (S x maxn), remdep (S x maxn: deposits strictly after day i)."""
    starts = np.asarray(starts)
    if mode == "cal":
        ends = np.array([ix.searchsorted(ix[s] + pd.DateOffset(years=1)) for s in starts])
        n = ends - starts
        mx = n.max(); dm = np.zeros((len(starts), mx), bool)
        for k, s in enumerate(starts):
            for j in range(1, 12):
                p = ix.searchsorted(ix[s] + pd.DateOffset(months=j)) - s
                if p < n[k]: dm[k, p] = True
    else:
        n = np.full(len(starts), nrows); mx = nrows; dm = np.zeros((len(starts), mx), bool)
        dm[:, every::every] = True
    rem = np.cumsum(dm[:, ::-1], axis=1)[:, ::-1] - dm   # deposits after day i
    return n, dm, rem


def starts_between(ix, lo, hi, step=3, mode="cal", nrows=252, first=0):
    s = np.arange(first, len(ix), step)
    if mode == "cal": ok = (ix[s] + pd.DateOffset(years=1)) <= ix[-1]
    else: ok = s + nrows < len(ix)
    s = s[ok]; d = ix[s]; return s[(d >= lo) & (d < hi)]


# ---------------------------------------------------------------- main sim
def sim(ix, LG, starts, sig, firms=(), k=0.7, G=10000., X0=400., dep=100., cap=45., f=1.0, band=0.0, mode="cal",
        legacy_weff=False, pas=None, mult=0.0, spread="legacy", sp_band=0.25, sp_fee=0.0007, liq=None, liq_pen=0.015,
        reserve=300., fee_x=1.0, tot=None, tail_tr=None, cont_after_wipe=True, ret=False, tp=True, pmap=None):
    """Returns dict p (P(goal)), lt100, med, n, (W final if ret)."""
    starts = np.asarray(starts); S = len(starts)
    n_s, dm, rem = windows(ix, starts, mode)
    T = int(n_s.max())
    if tail_tr is None: tail_tr = np.arange(len(ix)) < (ix < "2022").sum()
    lv = np.array([np.var(l["r"][tail_tr]) for l in LG]); tail = np.cumsum(lv[::-1])[::-1] / max(lv.sum(), 1e-30)
    W = np.full(S, X0); done = np.zeros(S, bool); Nsp = np.zeros(S); dead = np.zeros(S, bool)
    FS = []
    for nm, (ke, kf, tp_), mf, ev in firms:
        r = dict(G3.A[nm]); r["fee"] = r["fee"] * fee_x
        FS.append((r, G3.tables(nm, ke, kf, tp_, k), mf, ev))
    accts = [[[] for _ in FS] for _ in range(S)]
    dates = ix.strftime("%Y-%m-%d")
    for i in range(T):
        live = (i < n_s) & ~dead
        d = np.minimum(starts + i, len(ix) - 1)
        W = np.where(live & dm[:, i], W + dep, W)
        rd = rem[:, i]
        Gt = G - dep * rd                                    # wealth that locks the goal today
        if legacy_weff: Gt = G - dep * ((n_s - i) // 21)
        done |= live & (W >= Gt)
        W0 = W.copy(); prev = np.zeros(S); grp = -1
        left = n_s - i
        for j, l in enumerate(LG):
            act = live & ~done & (W > 1)
            if not act.any(): break
            if l["grp"] != grp: prev = np.zeros(S); grp = l["grp"]
            remt = np.maximum(left - 1 + tail[j], 1e-3)
            x = np.clip((W + dep * rd) / G, 1e-6, 0.999999) if not legacy_weff else np.clip((W + dep * ((n_s - i) // 21)) / G, 1e-6, 0.999999)
            lev = np.minimum(pdf(_ppf(x)) * G / (f * sig * np.sqrt(remt) * np.maximum(W, 1e-9)), cap)
            hd = l["held"][d] & act
            if band > 0:
                keep = hd & (np.abs(lev - prev) <= band * np.maximum(prev, 1e-9)); lev = np.where(keep, prev, lev)
            ch = hd & (np.abs(lev - prev) > 1e-9)
            rc = l["rc"][d] if np.ndim(l["rc"]) else l["rc"]
            cc = np.where(ch, rc * np.abs(lev - prev), 0) + lev * l["fixc"][d]
            W = np.where(act, W * (1 - cc), W)
            r = l["r"][d]; wv = l["w"][d]
            wiped = act & (1 + lev * wv <= 0)
            hit = act & ~wiped & tp & (W * (1 + lev * l["up"][d]) >= Gt)
            W = np.where(act, W * (1 + lev * r), W)
            W = np.where(hit, np.maximum(Gt, W), W)
            W = np.where(wiped | (act & (W <= 1)), 0.0, W)
            done |= hit
            prev = lev / np.maximum(1 + lev * r, 1e-9)
        # spread sleeve
        if pas is not None and mult > 0:
            pa = pas[d]
            if spread == "legacy":
                W = np.where(live & ~done & (W > 1), W + mult * pa * W0, W)
            else:
                a = live & ~done & (W > 1)
                pnl = Nsp * pa
                if liq is not None: pnl = pnl - liq[d] * Nsp / 2 * (liq_pen + sp_fee)
                W = np.where(a, W + pnl, W)
                tgt = mult * np.maximum(W, 0)
                reb = a & (np.abs(Nsp - tgt) > sp_band * tgt)
                W = np.where(reb, W - sp_fee * np.abs(Nsp - tgt), W)
                Nsp = np.where(reb, tgt, Nsp); Nsp = np.where(a, Nsp, 0.0)
            W = np.where(W <= 1, np.minimum(W, 0.0) * 0, W)
        # prop accounts (per start)
        if FS:
            for q in np.where(live & ~done)[0]:
                pi = h.pidx.get(dates[d[q]]) if pmap is None else (int(pmap[d[q]]) if pmap[d[q]] >= 0 else None)
                if pi is None: continue
                w = W[q]
                for jf, (r, Tb, mf, ev) in enumerate(FS):
                    acc = accts[q][jf]
                    nf = sum(a_["ph"] == "fund" for a_ in acc)
                    for a_ in acc:
                        if a_["ph"] == "hold" and nf < mf and w >= r["act"]:
                            w -= r["act"]; a_.clear(); a_.update(P.new_acct(r)); a_["ph"] = "fund"; nf += 1
                    ne = sum(a_["ph"] in ("eval", "hold") for a_ in acc)
                    while ne < ev and nf + ne < (tot or mf + ev) and w >= r["fee"] + r["act"] + reserve:
                        w -= r["fee"]; acc.append(P.new_acct(r)); ne += 1
                    nxt = []
                    for a_ in acc:
                        if a_["ph"] == "hold": nxt.append(a_); continue
                        was_eval = a_["ph"] == "eval"
                        b, w2 = P.step(a_, r, Tb, pi, w)
                        if not was_eval and b is None: nf -= 1
                        if b is not None and was_eval and b["ph"] == "fund":
                            if nf >= mf: w2 += r["act"]; b = dict(P.new_acct(r)); b["ph"] = "hold"
                            else: nf += 1
                        w = w2
                        if b is not None: nxt.append(b)
                    accts[q][jf] = nxt
                W[q] = w
            done |= live & (W >= Gt)
        if not cont_after_wipe:
            emp = np.array([not any(len(a_) for a_ in accts[q]) for q in range(S)]) if FS else np.ones(S, bool)
            dead |= live & ~done & (W <= 1) & emp
    fin = np.where(done, np.maximum(W, G), W)
    out = dict(p=float(np.mean(done | (fin >= G))), lt100=float(np.mean(fin < 100)), med=float(np.median(fin)), n=S)
    if ret: out["W"] = fin; out["done"] = done
    return out


fmt = lambda o: f"{o['p']:.0%} (<100 {o['lt100']:.0%}, n {o['n']})"


# ---------------------------------------------------------------- new book on the full real-CME index
_BK = {}
def book(src="real", gold=0.0, vm=True):
    """New book on all real CME days 2017-01..2026-11 (audit/lib.build: B real CME minute paths + jobs 2x, ON only after a
    down day (roll-fixed eudrift2 'base'), TREND = stack4 with the 2020-03-16 lump fixed + crypto_daily before, 20-day
    vol-managed, risk-parity weights + scale from 2020-03..2021). gold = GLD night sleeve multiple (1 = 1/3 of train risk,
    as edge4/e10). vm=False: no vol management (sleeve scale 1)."""
    key = (src, gold, vm)
    if key in _BK: return _BK[key]
    with contextlib.redirect_stdout(io.StringIO()):
        if "ref" not in _BK: _BK["ref"] = AL.build()
        X = AL.ext_index(); bk = AL.build(X, bsrc=src, trend="stack4+crypto", ref=_BK["ref"])
    if not vm:
        k = bk["k"]; w = bk["rp"]
        for c in ("ON", "TREND"):
            bk["P"][c] = np.where(bk["sc"][c] != 0, bk["P"][c] / bk["sc"][c], 0)
        bk["WP"]["TREND"] = bk["WP"]["TREND"] / np.where(bk["sc"]["TREND"] != 0, bk["sc"]["TREND"], 1)
        bk["cB"] = bk["cB"] / bk["sc"]["B"]
        bk["sc"] = {c: np.ones_like(v) for c, v in bk["sc"].items()}
    bk["gold"] = np.zeros(len(X))
    if gold:
        gd = pd.read_csv(f"{LAB}/edge4/gold_daily.csv", index_col=0, parse_dates=True).gold_vm.reindex(X).fillna(0).values
        tot = sum(bk["P"].values()); tr = np.asarray(bk["tr"])
        bk["gold"] = gold * gd * tot[tr].std() / gd[tr].std() / 3
    _BK[key] = bk; return bk


def book_legs(bk, haircut=1.0, mode="2leg", costs=None, step=30):
    """Legs from a book. haircut h: mean of B, ON, TREND, GOLD day returns -> h x full-sample mean (constant removed on
    active days). mode: 'daily' (1 leg), '2leg' (night = ON+TREND+GOLD, day = B), '30min' (audit make legs + band)."""
    b2 = dict(bk); b2["P"] = dict(bk["P"])
    t = b2["P"]["TREND"]; nz = t != 0
    if haircut != 1: b2["P"]["TREND"] = np.where(nz, t - (1 - haircut) * t[nz].mean(), 0)
    with contextlib.redirect_stdout(io.StringIO()):
        LG = AL.make(b2, step, 30, "low" if costs else "close", 1.0 if costs else 1.25, haircut)
    gd = bk["gold"]; gz = gd != 0
    if gz.any():
        gd = np.where(gz, gd - (1 - haircut) * gd[gz].mean(), 0)
        LG[0]["r"] = LG[0]["r"] + gd; LG[0]["w"] = LG[0]["w"] + 2 * np.minimum(gd, 0); LG[0]["up"] = LG[0]["up"] + np.maximum(gd, 0)
    c = costs or {}
    add_costs(LG, None, c.get("cost_b", 0.25), c.get("cost_on", 0.25), c.get("on_extra_pt", 0.0), c.get("swap", 0.0))
    non = sum(1 for l in LG if l["on"])
    if mode == "30min":
        for l in LG:
            if not l["on"]: l["grp"] = 1
        return LG
    if mode == "2leg": return collapse(LG, [list(range(non)), list(range(non, len(LG)))])
    return collapse(LG, [list(range(len(LG)))])


def day_total(LG): return sum(l["r"] for l in LG) - sum(l["fixc"] for l in LG)

CFD_MID = dict(cost_b=0.75, cost_on=1.5, on_extra_pt=1.5, swap=1.2e-4)     # audit a6 'CFD mid' (B rt 2.0 pt via src rt2)
CFD_SWAPFREE = dict(cost_b=0.75, cost_on=1.5, on_extra_pt=1.5, swap=0.0)
