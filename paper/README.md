# Paper bot scoreboard (fake money, started 2026-11-27)

days: 26 | book return: +0.60% | Sharpe so far: +1.31 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.261% | 1 |
| CARRY | +0.720% | 25 |
| GOLD | -0.995% | 12 |
| ON | +0.624% | 3 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 375.54** | trading days used 14/31 | leverage now 59.9x (cap 92)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-08 23:53 | ON | 33.6 | 0.571 | 0.00612 | 415.91 | 464.67 | night 2026-12-07 |
| 12-08 23:53 | GOLD | 41.9 | 0.243 | 0.00059 | 464.67 | 467.44 | night 2026-12-07 |
| 12-10 03:53 | GOLD | 41.9 | 0.243 | 0.00596 | 467.44 | 495.77 | night 2026-12-08 |
| 12-11 15:08 | GOLD | 41.9 | 0.243 | -0.03222 | 495.77 | 333.31 | night 2026-12-09 |
| 12-17 18:11 | ON | 62.4 | 0.571 | 0.01392 | 333.31 | 498.55 | night 2026-12-16 |
| 12-17 18:11 | GOLD | 41.9 | 0.243 | 0.00185 | 498.55 | 507.93 | night 2026-12-16 |
| 12-17 22:21 | B | 40.5 | 0.356 | 0.00417 | 507.93 | 538.44 | B 17:21 |
| 12-18 17:57 | GOLD | 41.9 | 0.243 | -0.01751 | 538.44 | 442.51 | night 2026-12-17 |
| 12-21 21:25 | GOLD | 41.9 | 0.243 | -0.006 | 442.51 | 415.49 | night 2026-12-18 |
| 12-22 19:47 | GOLD | 41.9 | 0.243 | -0.00646 | 415.49 | 388.2 | night 2026-12-21 |
| 12-22 19:47 | B | 40.5 | 0.356 | 0.00023 | 388.2 | 389.5 | B 12-22 12:30 |
| 12-22 19:47 | B | 40.5 | 0.356 | -0.00249 | 389.5 | 375.54 | B 12-22 13:00 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-21 | state running  | equity **EUR 148.36**

| time UTC | sleeve | notional x | unit ret | before | after | note |
|---|---|---|---|---|---|---|
| 12-22 19:47 | B | 260.3 | 0.00023 | 400.0 | 424.3 | B 12-22 12:30 |
| 12-22 19:47 | B | 261.6 | -0.00249 | 424.3 | 148.36 | B 12-22 13:00 |

11 days: doubled 18%, ended below 100 9%, no-trade/flat 73%

```
   started   result  equity
2026-11-30 day over   400.0
2026-12-02 day over   400.0
2026-12-03 day over   400.0
2026-12-04     bust     0.0
2026-12-07  DOUBLED   800.0
2026-12-08 day over   400.0
2026-12-09 day over   400.0
2026-12-16  DOUBLED   800.0
2026-12-17 day over   400.0
2026-12-18 day over   400.0
```

last 10 ledger rows:

```
      date sleeve       ret                  note
2026-12-18  CARRY -0.000152         raw -0.00506%
2026-12-19  TREND  0.000000       pos BTC 0 ETH 0
2026-12-19  CARRY  0.000812         raw +0.02708%
2026-12-20  TREND  0.000000       pos BTC 0 ETH 0
2026-12-20  CARRY  0.000927         raw +0.03091%
2026-12-21   GOLD -0.001201          raw -0.6003%
2026-12-21      B  0.000000 raw +0.0000% trades 0
2026-12-21  TREND  0.000000       pos BTC 0 ETH 0
2026-12-21  CARRY  0.000191         raw +0.00635%
2026-12-22   GOLD -0.001292          raw -0.6459%
```
