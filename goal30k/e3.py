"""PRE-REGISTERED 2026-11-28: deposits needed for 30k in 12 mo at 80%. Plans S0 and A2 (fixed settings), cautious k0.7 primary.
Deposits 100..1500/mo. Also goal 4k/4.5k at +100 to pin the max goal at 80%."""
import sys; sys.path.insert(0, "goal30k")
from lib import *
A2 = [(TF, (3, 1, 500), 5, 1)]
for dep in (100, 300, 500, 800, 1000, 1200, 1500):
    r = [sim(g.R, H.PA, [], dep=dep), sim(FWD, H.PA26, [], dep=dep), sim(g.R, H.PA, A2, k=0.7, dep=dep), sim(FWD, H.PA26, A2, k=0.7, dep=dep), sim(FWD, H.PA26, A2, k=1.0, dep=dep)]
    print(f"dep {dep}: S0 bt {r[0][0]:.0%} caut {r[1][0]:.0%} | A2 k0.7 bt {r[2][0]:.0%} caut {r[3][0]:.0%} wipe {r[3][1]:.0%} | A2 k1 caut {r[4][0]:.0%}", flush=True)
for G in (3000., 4000., 4500.):
    a = sim(FWD, H.PA26, A2, k=0.7, G=G); b = sim(g.R, H.PA, A2, k=0.7, G=G); c = sim(FWD, H.PA26, [], G=G)
    print(f"goal {G:.0f} +100: A2 k0.7 bt {b[0]:.0%} caut {a[0]:.0%} | S0 caut {c[0]:.0%}", flush=True)
