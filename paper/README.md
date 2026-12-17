# Paper bot scoreboard (fake money, started 2026-11-27)

days: 21 | book return: +0.71% | Sharpe so far: +2.05 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.000% | 0 |
| CARRY | +0.481% | 20 |
| GOLD | -0.395% | 9 |
| ON | +0.624% | 3 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 507.93** | trading days used 11/31 | leverage now 34.3x (cap 100)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-01 16:06 | GOLD | 41.9 | 0.243 | 0.00292 | 400.0 | 411.88 | night 2026-11-30 |
| 12-03 15:33 | GOLD | 41.9 | 0.243 | 0.02418 | 411.88 | 513.18 | night 2026-12-02 |
| 12-04 21:19 | GOLD | 41.9 | 0.243 | -0.00595 | 513.18 | 482.1 | night 2026-12-03 |
| 12-08 02:44 | ON | 33.6 | 0.571 | -0.00396 | 482.1 | 445.46 | night 2026-12-04 |
| 12-08 02:45 | GOLD | 41.9 | 0.243 | -0.00652 | 445.46 | 415.91 | night 2026-12-04 |
| 12-08 23:53 | ON | 33.6 | 0.571 | 0.00612 | 415.91 | 464.67 | night 2026-12-07 |
| 12-08 23:53 | GOLD | 41.9 | 0.243 | 0.00059 | 464.67 | 467.44 | night 2026-12-07 |
| 12-10 03:53 | GOLD | 41.9 | 0.243 | 0.00596 | 467.44 | 495.77 | night 2026-12-08 |
| 12-11 15:08 | GOLD | 41.9 | 0.243 | -0.03222 | 495.77 | 333.31 | night 2026-12-09 |
| 12-17 18:11 | ON | 62.4 | 0.571 | 0.01392 | 333.31 | 498.55 | night 2026-12-16 |
| 12-17 18:11 | GOLD | 41.9 | 0.243 | 0.00185 | 498.55 | 507.93 | night 2026-12-16 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-16 | state done DOUBLED | equity **EUR 800.00**

| time UTC | sleeve | notional x | unit ret | before | after | note |
|---|---|---|---|---|---|---|
| 12-17 18:11 | ON | 253.3 | 0.01392 | 400.0 | 1810.06 | night 2026-12-16 |

9 days: doubled 22%, ended below 100 11%, no-trade/flat 67%

```
   started   result  equity
2026-11-27 day over   400.0
2026-11-30 day over   400.0
2026-12-02 day over   400.0
2026-12-03 day over   400.0
2026-12-04     bust     0.0
2026-12-07  DOUBLED   800.0
2026-12-08 day over   400.0
2026-12-09 day over   400.0
2026-12-16  DOUBLED   800.0
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-13  CARRY -0.000425              raw -0.01416%
2026-12-14  TREND  0.000000            pos BTC 0 ETH 0
2026-12-14  CARRY  0.000779              raw +0.02596%
2026-12-15  TREND  0.000000            pos BTC 0 ETH 0
2026-12-15  CARRY  0.000152              raw +0.00506%
2026-12-16      B  0.000000      raw +0.0000% trades 0
2026-12-16  TREND  0.000000            pos BTC 0 ETH 0
2026-12-16  CARRY -0.000462              raw -0.01540%
2026-12-17     ON  0.005400 raw +1.3918% exit 26884.25
2026-12-17   GOLD  0.000370               raw +0.1850%
```
