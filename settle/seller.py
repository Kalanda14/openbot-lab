"""EXPLORATORY (idea came from the SETTLE result, so both halves are already partly seen): rest a bid on the loser at 1-5c after the
deadline = be the maker that real 95-99c taker buyers hit. No maker fee. Every print = a real maker fill. h 12-36.
Realistic share: we are one of many makers, so take SHARE of each print, max $5 risk per event."""
import sys; sys.argv = ["x", "data"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from agg import *
g = np.random.default_rng(0)
for lab, f in (("until 2026-04", lambda r: r["end"] < CUT), ("from 2026-05", lambda r: r["end"] >= CUT)):
    ev = collections.defaultdict(lambda: [0., 0.]); days = 215; one = []; seen = set()
    for share, cap in ((1, 1e9), (.1, 5)):
        ev = collections.defaultdict(lambda: [0., 0.])
        for r in R:
            if not f(r): continue
            for t, k, p, s in r["T"]:
                if 12 <= (t - r["end"]) / 3600 <= 36 and .95 <= p <= .990001:
                    e = ev[r["ev"]]; risk = min(s * share * (1 - p), cap - e[0])
                    if risk > 0: e[0] += risk; e[1] += risk * ((1 - r["px"][k]) / (1 - p) - 1)
        a = np.array(list(ev.values())); i = g.integers(0, len(a), (3000, len(a))) if len(a) < 9000 else np.array([g.integers(0, len(a), len(a)) for _ in range(500)])
        m = a[i, 1].sum(1); top = np.sort(a[:, 1])[::-1]
        print(f"{lab} share {share:.0%} cap ${cap:g}: events {len(a)}, risk ${a[:,0].sum()/days:.1f}/day, profit ${a[:,1].sum()/days:+.2f}/day, CI {np.quantile(m,.025)/days:+.2f}..{np.quantile(m,.975)/days:+.2f}, win events {np.mean(a[:,1]>0):.1%}, without best 5 events ${top[5:].sum()/days:+.2f}/day")
