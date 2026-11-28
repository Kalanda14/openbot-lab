"""Only +100/mo: search prop settings (ke,kf,tp), accounts, reserve, own cap, spread mult. Goal 20k/30k, 12 mo.
Selection over many cells -> best cell is optimistic; check neighbours."""
import itertools, numpy as np, fullplan as F, goal80 as g, hybrid4 as H
fwd = g.R - g.R.mean() + 1.2 * g.R.std() / np.sqrt(252)
res = []
for ke, kf, tp in [(3,1,500),(3,2,500),(3,1,800),(5,1,500),(5,2,800),(3,2,1000),(2,1,300),(3,1,300)]:
    F.ENG["T"] = ("Tradeify Select Flex 50K", (ke, kf, tp), 0)
    for n, rs, cap, mult in itertools.product((3, 5, 10), (100, 300), (45, 100), (5, 8)):
        for G in (20000., 30000.):
            g.G = G
            a = F.sim(g.R, H.PA, "T", n, mult=mult, cap=cap, reserve=rs); b = F.sim(fwd, H.PA26, "T", n, mult=mult, cap=cap, reserve=rs)
            res.append((G, ke, kf, tp, n, rs, cap, mult, a[0], b[0], a[1], b[1]))
import pandas as pd
d = pd.DataFrame(res, columns="G ke kf tp n rs cap mult bt caut wbt wcaut".split())
d.to_csv("goal100.csv", index=False)
for G, x in d.groupby("G"):
    print(f">> goal {G:.0f}: top 8 by cautious"); print(x.sort_values("caut", ascending=False).head(8).to_string(index=False))
