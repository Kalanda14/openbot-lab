"""goal30k library: fullplan.sim generalised.
- several prop FIRMS at once, each with its own rules, B shape (ke, kf, tp) and a per-firm cap on FUNDED accounts
  (2026 web check: Tradeify 5 funded per person/household across all types; FundedNext 5 active; Apex 20 but no full bots)
- evals: at most `ev` open evals per firm at once; a passed eval waits ('hold') until a funded slot is free
- prop HAIRCUT k: B minute paths keep only k x their average daily edge (drift removed along the day, like the
  propsim no-edge control). k=1 = full backtest edge, k=0 = no edge.
Run from ~/Projects/openbot-lab with /usr/local/bin/python3.
"""
import os, sys, contextlib, io
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
with contextlib.redirect_stdout(io.StringIO()):
    import numpy as np, fullplan as F, propsim as P, hybrid as h, hybrid4 as H, goal80 as g

A = F.A
FWD = g.R - g.R.mean() + 1.2 * g.R.std() / np.sqrt(252)   # own book cut to Sharpe 1.2
MU = h.m[:, -1].mean()                                     # B $/day per MNQ, 2017-26
RAMP = np.linspace(0, 1, h.m.shape[1])[None, :]
_cache = {}


def tables(name, ke, kf, tp, k):
    key = (name, ke, kf, tp, k)
    if key not in _cache:
        cut = (1 - k) * MU * RAMP
        m, lo = h.m - cut, h.lo - cut
        r = A[name]
        _cache[key] = tuple(P.day_table(m, lo, x, tp, None, r.get("dll")) for x in (ke, kf, kf))
    return _cache[key]


def sim(R, pas, firms, k=1.0, tot=None, mult=12, cap=45, dep=100, days=252, reserve=300, G=30000., step=3, fee_x=1.0):
    """firms = list of (rule name, (ke, kf, tp), max funded, max open evals). Returns P(goal), P(end<100), median end."""
    F_ = []
    for nm, (ke, kf, tp), mf, ev in firms:
        r = dict(A[nm]); r["fee"] = r["fee"] * fee_x
        F_.append((r, tables(nm, ke, kf, tp, k), mf, ev))
    out = []
    for s in range(H.start0, len(R) - days, step):
        W = g.X0; accts = [[] for _ in F_]
        for i in range(days):
            left = days - i
            if i and i % 21 == 0: W += dep
            weff = W + dep * (left // 21)
            if weff >= G: W = G + 1; break
            z = g.norm.ppf(max(weff / G, 1e-6))
            lev = min(g.norm.pdf(z) * G / (g.sig_tr * np.sqrt(left) * max(W, 1e-9)), cap)
            W *= 1 + lev * R[s + i] + mult * pas[s + i]
            if W <= 1: W = 0.0
            pi = h.pidx.get(h.dates[s + i])
            if pi is not None:
                for j, (r, T, mf, ev) in enumerate(F_):
                    acc = accts[j]
                    nf = sum(a["ph"] in ("fund",) for a in acc)
                    # promote held accounts into free funded slots
                    for a in acc:
                        if a["ph"] == "hold" and nf < mf and W >= r["act"]:
                            W -= r["act"]; a.clear(); a.update(P.new_acct(r)); a["ph"] = "fund"; nf += 1
                    ne = sum(a["ph"] in ("eval", "hold") for a in acc)
                    while ne < ev and nf + ne < (tot or mf + ev) and W >= r["fee"] + r["act"] + reserve:
                        W -= r["fee"]; acc.append(P.new_acct(r)); ne += 1
                    nxt = []
                    for a in acc:
                        if a["ph"] == "hold": nxt.append(a); continue
                        was_eval = a["ph"] == "eval"
                        b, W2 = P.step(a, r, T, pi, W)
                        if not was_eval and b is None: nf -= 1
                        if b is not None and was_eval and b["ph"] == "fund":
                            if nf >= mf:  # passed but no funded slot: give back activation, hold
                                W2 += r["act"]; b = dict(P.new_acct(r)); b["ph"] = "hold"
                            else: nf += 1
                        W = W2
                        if b is not None: nxt.append(b)
                    accts[j] = nxt
            if W >= G: W = G + 1; break
            if W <= 0 and not any(accts): break
        out.append(W)
    global LAST
    o = np.array(out); LAST = o; return np.mean(o >= G), np.mean(o < 100), float(np.median(o)), len(o)


TF = "Tradeify Select Flex 50K"; FN = "FundedNext Flex 50K"; AP = "Apex EOD 50K"; LU = "Lucid Flex 50K"; TS = "Topstep 50K Standard"
