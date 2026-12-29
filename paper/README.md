# Paper bot scoreboard (fake money, started 2026-11-27)

days: 33 | book return: +0.41% | Sharpe so far: +0.77 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.120% | 2 |
| CARRY | +0.904% | 32 |
| GOLD | -1.263% | 16 |
| ON | +0.659% | 5 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 314.48** | trading days used 18/31 | leverage now 71.5x (cap 71)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-17 22:21 | B | 40.5 | 0.356 | 0.00417 | 507.93 | 538.44 | B 17:21 |
| 12-18 17:57 | GOLD | 41.9 | 0.243 | -0.01751 | 538.44 | 442.51 | night 2026-12-17 |
| 12-21 21:25 | GOLD | 41.9 | 0.243 | -0.006 | 442.51 | 415.49 | night 2026-12-18 |
| 12-22 19:47 | GOLD | 41.9 | 0.243 | -0.00646 | 415.49 | 388.2 | night 2026-12-21 |
| 12-22 19:47 | B | 40.5 | 0.356 | 0.00023 | 388.2 | 389.5 | B 12-22 12:30 |
| 12-22 19:47 | B | 40.5 | 0.356 | -0.00249 | 389.5 | 375.54 | B 12-22 13:00 |
| 12-23 19:26 | ON | 62.4 | 0.571 | -0.00056 | 375.54 | 368.09 | night 2026-12-22 |
| 12-23 19:26 | GOLD | 41.9 | 0.243 | -0.00673 | 368.09 | 342.88 | night 2026-12-22 |
| 12-24 19:22 | GOLD | 70.2 | 0.243 | 0.00495 | 342.88 | 371.83 | night 2026-12-23 |
| 12-28 23:10 | GOLD | 70.2 | 0.243 | -0.01081 | 371.83 | 303.27 | night 2026-12-24 |
| 12-29 20:36 | ON | 62.4 | 0.562 | 0.00146 | 303.27 | 318.83 | night 2026-12-28 |
| 12-29 20:36 | GOLD | 70.2 | 0.239 | -0.00081 | 318.83 | 314.48 | night 2026-12-28 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-28 | state running  | equity **EUR 545.94**

| time UTC | sleeve | notional x | unit ret | before | after | note |
|---|---|---|---|---|---|---|
| 12-29 20:36 | ON | 249.3 | 0.00146 | 400.0 | 545.94 | night 2026-12-28 |

15 days: doubled 13%, ended below 100 7%, no-trade/flat 80%

```
   started   result  equity
2026-12-07  DOUBLED  800.00
2026-12-08 day over  400.00
2026-12-09 day over  400.00
2026-12-16  DOUBLED  800.00
2026-12-17 day over  400.00
2026-12-18 day over  400.00
2026-12-21 day over  148.36
2026-12-22 day over  343.56
2026-12-23 day over  400.00
2026-12-24 day over  400.00
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-26  TREND  0.000000            pos BTC 0 ETH 0
2026-12-26  CARRY  0.000019              raw +0.00062%
2026-12-27  TREND  0.000000            pos BTC 0 ETH 0
2026-12-27  CARRY  0.000491              raw +0.01636%
2026-12-28   GOLD -0.002163               raw -1.0814%
2026-12-28      B  0.000000      raw +0.0000% trades 0
2026-12-28  TREND  0.000000            pos BTC 0 ETH 0
2026-12-28  CARRY -0.000204              raw -0.00680%
2026-12-29     ON  0.000568 raw +0.1463% exit 28230.25
2026-12-29   GOLD -0.000163               raw -0.0813%
```
