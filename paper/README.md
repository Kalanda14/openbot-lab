# Paper bot scoreboard (fake money, started 2026-11-27)

days: 34 | book return: +0.41% | Sharpe so far: +0.75 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | -0.002% | 3 |
| CARRY | +0.975% | 34 |
| GOLD | -1.259% | 17 |
| ON | +0.705% | 6 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 311.55** | trading days used 19/31 | leverage now 70.5x (cap 71)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-22 19:47 | B | 40.5 | 0.356 | -0.00249 | 389.5 | 375.54 | B 12-22 13:00 |
| 12-23 19:26 | ON | 62.4 | 0.571 | -0.00056 | 375.54 | 368.09 | night 2026-12-22 |
| 12-23 19:26 | GOLD | 41.9 | 0.243 | -0.00673 | 368.09 | 342.88 | night 2026-12-22 |
| 12-24 19:22 | GOLD | 70.2 | 0.243 | 0.00495 | 342.88 | 371.83 | night 2026-12-23 |
| 12-28 23:10 | GOLD | 70.2 | 0.243 | -0.01081 | 371.83 | 303.27 | night 2026-12-24 |
| 12-29 20:36 | ON | 62.4 | 0.562 | 0.00146 | 303.27 | 318.83 | night 2026-12-28 |
| 12-29 20:36 | GOLD | 70.2 | 0.239 | -0.00081 | 318.83 | 314.48 | night 2026-12-28 |
| 12-30 20:00 | ON | 62.4 | 0.621 | 0.0012 | 314.48 | 329.07 | night 2026-12-29 |
| 12-30 20:00 | GOLD | 70.2 | 0.265 | 0.00017 | 329.07 | 330.13 | night 2026-12-29 |
| 12-30 20:00 | B | 76.7 | 0.356 | 0.00028 | 330.13 | 332.7 | B 12-30 13:30 |
| 12-31 00:43 | B | 76.7 | 0.356 | 0.0011 | 332.7 | 342.74 | B 12-30 15:00 |
| 12-31 00:43 | B | 76.7 | 0.356 | -0.00333 | 342.74 | 311.55 | B 12-30 15:30 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-30 | state running  | equity **EUR 400.00**


17 days: doubled 12%, ended below 100 6%, no-trade/flat 82%

```
   started   result  equity
2026-12-09 day over  400.00
2026-12-16  DOUBLED  800.00
2026-12-17 day over  400.00
2026-12-18 day over  400.00
2026-12-21 day over  148.36
2026-12-22 day over  343.56
2026-12-23 day over  400.00
2026-12-24 day over  400.00
2026-12-28 day over  545.94
2026-12-29 day over  437.10
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-29     ON  0.000568 raw +0.1463% exit 28230.25
2026-12-29   GOLD -0.000163               raw -0.0813%
2026-12-29  TREND  0.000000            pos BTC 0 ETH 0
2026-12-29  CARRY  0.000270              raw +0.00899%
2026-12-29      B  0.000000      raw +0.0000% trades 0
2026-12-30     ON  0.000464 raw +0.1196% exit 28056.25
2026-12-30   GOLD  0.000035               raw +0.0174%
2026-12-30  TREND  0.000000            pos BTC 0 ETH 0
2026-12-30  CARRY  0.000440              raw +0.01465%
2026-12-30      B -0.001215      raw -0.1940% trades 4
```
