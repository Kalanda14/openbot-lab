"""Cache full Binance USDT-M funding history for all 923 um perps (data/fund/).
Symbols in data/priority.txt (event symbols) first."""
import os
import common
syms = common.um_symbols()
pr = open(f"{common.D}/priority.txt").read().split() if os.path.exists(f"{common.D}/priority.txt") else []
order = pr + [s for s in syms if s not in set(pr)]
for i, s in enumerate(order):
    f = common.funding(s)
    if i % 25 == 0:
        print(i, s, len(f), flush=True)
print("done", flush=True)
