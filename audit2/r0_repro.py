"""Step 0: reproduce goal30k A2 k0.7 G=10k (84% backtest / 48% cautious) with lib3 in legacy mode."""
import sys; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
import time
ix = g.S.index; A2 = [(TF, (3, 1, 500), 5, 1)]
H.start0 = int(ix.searchsorted(pd.Timestamp("2023-06-05"))); st = np.arange(H.start0, len(ix) - 252, 3)
t = time.time()
for nm, R, pa in (("backtest", g.R, H.PA), ("cautious", G3.FWD, H.PA26)):
    o = sim(ix, daily_leg(R), st, g.sig_tr, firms=A2, k=0.7, mode="rows", legacy_weff=True, pas=pa, mult=12, cap=45, cont_after_wipe=False)
    old = G3.sim(R, pa, A2, k=0.7, G=10000.)
    print(nm, "lib3:", fmt(o), "| goal30k:", old, f"{time.time()-t:.0f}s", flush=True)
