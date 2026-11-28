"""fullplan.sim with bigger goals ($20k / $30k), more prop accounts, bigger monthly deposits. Rules fixed in fullplan.py."""
import sys, time, numpy as np, fullplan as F, goal80 as g, hybrid4 as H
fwd = g.R - g.R.mean() + 1.2 * g.R.std() / np.sqrt(252)
G = float(sys.argv[1]); g.G = G
print("| goal | engine | accts | dep/mo | backtest | cautious | wipe bt/caut |", flush=True)
for eng in ("Tradeify Flex", "FundedNext Flex"):
    for n in (2, 3, 5):
        for dep in (100, 300, 500):
            t = time.time(); a = F.sim(g.R, H.PA, eng, n, dep=dep); b = F.sim(fwd, H.PA26, eng, n, dep=dep)
            print(f"| {G/1e3:.0f}k | {eng} | {n} | {dep} | {a[0]:.0%} | {b[0]:.0%} | {a[1]:.0%}/{b[1]:.0%} | {time.time()-t:.0f}s", flush=True)
