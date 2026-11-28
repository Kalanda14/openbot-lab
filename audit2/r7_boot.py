"""Step 7: uncertainty of the central case C. Stationary-ish block bootstrap: rebuild a 2017-09..2026-11-long history from
random 3-month blocks of real days (own book legs, prop B paths, spread, liquidation flags move together), then P(10k)
over all 12-month starts of that history. 200 replicates. Also: number of independent 12-month windows in the data."""
import sys, time; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
t0 = time.time(); X = AL.ext_index(); A2 = [(TF, (3, 1, 500), 5, 1)]
PA_c = spread_on(X, 0.037); LQ5 = liq_days(X, 5)
def setup(gold=0.0, costs=CFD_MID, h_=0.7):
    bk = book("rt2", gold); tr = np.asarray(bk["tr"])
    return book_legs(bk, h_, "2leg", costs), day_total(book_legs(bk, 1.0, "2leg", costs))[tr].std(), tr
PM = np.array([h.pidx.get(d, -1) for d in X.strftime("%Y-%m-%d")])
m0 = X >= "2017-09-01"; rows = np.where(m0)[0]
mon = (X[rows].year * 12 + X[rows].month).values; um = np.unique(mon); blocks = [rows[np.isin(mon, um[i:i + 3])] for i in range(0, len(um) - 2)]
nb = int(np.ceil(len(um) / 3))
def rep(LG, s, tr, rng):
    pick = rng.integers(0, len(blocks), nb); perm, fd = [], []
    for b_, bi in enumerate(pick):
        for k_, mm in enumerate(np.unique(mon[np.isin(rows, blocks[bi])])):
            rr = blocks[bi][mon[np.isin(rows, blocks[bi])] == mm]
            base = pd.Timestamp(2000 + (3 * b_ + k_) // 12, (3 * b_ + k_) % 12 + 1, 1)
            perm += list(rr); fd += [base + pd.Timedelta(days=q) for q in range(len(rr))]
    perm = np.array(perm); fx = pd.DatetimeIndex(fd)
    LGp = [{k: (v[perm] if isinstance(v, np.ndarray) and v.shape[:1] == (len(X),) else v) for k, v in l.items()} for l in LG]
    st = starts_between(fx, "1900", "2100", 5)
    o = sim(fx, LGp, st, s, firms=A2, k=0.7, cap=45, pas=PA_c[perm], mult=1.25, spread="real", liq=LQ5[perm], pmap=PM[perm], tail_tr=tr[perm])
    return o["p"]
for nm, args in (("C central", {}), ("C + gold x0.5 + swap-free", dict(gold=0.5, costs=CFD_SWAPFREE))):
    LG, s, tr = setup(**args); rng = np.random.default_rng(7)
    ps = np.array([rep(LG, s, tr, rng) for _ in range(200)])
    print(f"{nm}: bootstrap P(10k) mean {ps.mean():.0%}, median {np.median(ps):.0%}, 80% band {np.percentile(ps, 10):.0%}-{np.percentile(ps, 90):.0%}, "
          f"95% band {np.percentile(ps, 2.5):.0%}-{np.percentile(ps, 97.5):.0%}, share of replicates >= 80%: {(ps >= 0.8).mean():.1%} | {time.time()-t0:.0f}s", flush=True)
print(f"independent non-overlapping 12-month windows in 2017-09..2026-11: {len(um) // 12}")
