import sys, time; sys.path.insert(0, "goal30k")
from lib import *
g.G = 30000.
F.ENG["X"] = (TF, (3, 1, 500), 0)
for nm, R, pa in (("bt", g.R, H.PA), ("caut", FWD, H.PA26)):
    print(nm, "fullplan n10", F.sim(R, pa, "X", 10, mult=12, cap=45, reserve=300))
    print(nm, "lib tot10", sim(R, pa, [(TF, (3, 1, 500), 10, 10)], tot=10))
