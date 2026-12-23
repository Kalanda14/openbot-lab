# Paper bot scoreboard (fake money, started 2026-11-27)

days: 27 | book return: +0.25% | Sharpe so far: +0.53 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.120% | 2 |
| CARRY | +0.665% | 26 |
| GOLD | -1.129% | 13 |
| ON | +0.602% | 4 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 342.88** | trading days used 15/31 | leverage now 67.9x (cap 81)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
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
| 12-23 19:26 | ON | 62.4 | 0.571 | -0.00056 | 375.54 | 368.09 | night 2026-12-22 |
| 12-23 19:26 | GOLD | 41.9 | 0.243 | -0.00673 | 368.09 | 342.88 | night 2026-12-22 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-22 | state running  | equity **EUR 343.56**

| time UTC | sleeve | notional x | unit ret | before | after | note |
|---|---|---|---|---|---|---|
| 12-23 19:26 | ON | 253.3 | -0.00056 | 400.0 | 343.56 | night 2026-12-22 |

12 days: doubled 17%, ended below 100 8%, no-trade/flat 75%

```
   started   result  equity
2026-12-02 day over  400.00
2026-12-03 day over  400.00
2026-12-04     bust    0.00
2026-12-07  DOUBLED  800.00
2026-12-08 day over  400.00
2026-12-09 day over  400.00
2026-12-16  DOUBLED  800.00
2026-12-17 day over  400.00
2026-12-18 day over  400.00
2026-12-21 day over  148.36
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-21   GOLD -0.001201               raw -0.6003%
2026-12-21      B  0.000000      raw +0.0000% trades 0
2026-12-21  TREND  0.000000            pos BTC 0 ETH 0
2026-12-21  CARRY  0.000191              raw +0.00635%
2026-12-22   GOLD -0.001292               raw -0.6459%
2026-12-22  TREND  0.000000            pos BTC 0 ETH 0
2026-12-22  CARRY -0.000550              raw -0.01832%
2026-12-22      B -0.001410      raw -0.2252% trades 2
2026-12-23     ON -0.000216 raw -0.0557% exit 27809.75
2026-12-23   GOLD -0.001346               raw -0.6732%
```
