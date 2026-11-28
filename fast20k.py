"""$20k with only +100/mo: shortest months to 80% cautious. All prop engines in fullplan + setting grid."""
import itertools, numpy as np, pandas as pd, fullplan as F, goal80 as g, hybrid4 as H
fwd = g.R - g.R.mean() + 1.2 * g.R.std() / np.sqrt(252)
g.G = 20000.
firms = {"Tradeify": "Tradeify Select Flex 50K", "FundedNext": "FundedNext Flex 50K", "Apex": "Apex EOD 50K", "TopstepStd": "Topstep 50K Standard"}
rows = []
for (fn, nm), (ke, kf, tp), n, rs, mult in itertools.product(firms.items(), [(3,1,500),(3,2,500),(3,1,800),(2,1,500),(5,1,800),(5,2,800)],
                                                          (5, 10, 20), (100, 300), (8, 12)):
    F.ENG["X"] = (nm, (ke, kf, tp), 0)
    for mo in (12, 13, 14, 15):
        b = F.sim(fwd, H.PA26, "X", n, mult=mult, cap=45, reserve=rs, days=21 * mo)
        if b[0] >= 0.8 or mo == 15:
            a = F.sim(g.R, H.PA, "X", n, mult=mult, cap=45, reserve=rs, days=21 * mo)
            rows.append((fn, ke, kf, tp, n, rs, mult, mo, a[0], b[0], b[1])); break
d = pd.DataFrame(rows, columns="firm ke kf tp n rs mult months bt caut wipe".split())
d.to_csv("fast20k.csv", index=False)
print(d.sort_values(["months", "caut"], ascending=[True, False]).head(20).to_string(index=False))
