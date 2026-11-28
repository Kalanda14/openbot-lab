"""Step 5 (PRE-REGISTERED): sizing choice tuned on EARLY starts only (2017-09..2022), judged on LATE (2023-06..2025-11).
Grid: legs {2leg, 30min band .25} x f {1.0, 0.75, 0.5} x cap {30, 45, 60, 100} = 24 variants.
Fixed: haircut h=0.7 (own + prop), CFD mid costs (rt2 paths), spread 1.25x real (Lv 5, c .5) at 2026 level, A2 prop,
+100/mo, goal 10k, 12 calendar months. Pick = best early P(10k); report its late P and the late rank."""
import sys, time; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
t0 = time.time(); X = AL.ext_index(); A2 = [(TF, (3, 1, 500), 5, 1)]
E = starts_between(X, "2017-09-01", "2023-01-01", 4); L_ = starts_between(X, "2023-06-05", "2030", 3)
PA_c = spread_on(X, 0.037); LQ5 = liq_days(X, 5)
bk = book("rt2"); tr = np.asarray(bk["tr"])
res = []
for mode in ("2leg", "30min"):
    LG = book_legs(bk, 0.7, mode, CFD_MID); s = day_total(book_legs(bk, 1.0, mode, CFD_MID))[tr].std()
    for f in (1.0, 0.75, 0.5):
        for cap in (30, 45, 60, 100):
            kw = dict(firms=A2, k=0.7, cap=cap, f=f, band=0.25 if mode == "30min" else 0, pas=PA_c, mult=1.25, spread="real", liq=LQ5)
            e = sim(X, LG, E, s, **kw); l = sim(X, LG, L_, s, **kw)
            res.append((mode, f, cap, e["p"], l["p"], e["lt100"], l["lt100"]))
            print(f"| {mode} | {f} | {cap} | {e['p']:.0%} | {l['p']:.0%} | {e['lt100']:.0%} / {l['lt100']:.0%} | {time.time()-t0:.0f}s |", flush=True)
D = pd.DataFrame(res, columns=["mode", "f", "cap", "early", "late", "e100", "l100"])
b = D.early.idxmax(); D["late_rank"] = D.late.rank(ascending=False)
print("PICK (best early):", D.loc[b].to_dict()); print("late best:", D.loc[D.late.idxmax()].to_dict())
print("baseline (2leg f1 cap45):", D[(D["mode"] == "2leg") & (D.f == 1.0) & (D.cap == 45)].to_dict("records"))
D.to_csv("audit2/r5_sizing.csv", index=False)
