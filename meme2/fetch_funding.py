"""Cache full Binance USDT-M funding history for all 923 um perps (data/fund/)."""
import common
syms = common.um_symbols()
for i, s in enumerate(syms):
    f = common.funding(s)
    if i % 50 == 0:
        print(i, s, len(f), flush=True)
print("done")
