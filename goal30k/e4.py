"""Loss odds for the fixed plans, goal 30k, +100/mo, 12 mo: P(end < money put in = $1,500), P(end < $750)."""
import sys; sys.path.insert(0, "goal30k")
import lib
from lib import *
A2 = [(TF, (3, 1, 500), 5, 1)]
for nm, fi, k in (("S0", [], 1.0), ("A2 k1", A2, 1.0), ("A2 k0.7", A2, 0.7)):
    for case, R, pa in (("bt", g.R, H.PA), ("caut", FWD, H.PA26)):
        p = sim(R, pa, fi, k=k); o = lib.LAST
        print(f"{nm} {case}: P30k {p[0]:.0%} | end<1500 {np.mean(o<1500):.0%} | end<750 {np.mean(o<750):.0%} | end<100 {p[1]:.0%} | p25 ${np.percentile(o,25):,.0f} median ${p[2]:,.0f}")
