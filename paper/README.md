# Paper bot scoreboard (fake money, started 2026-11-27)

days: 35 | book return: +0.75% | Sharpe so far: +1.32 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.012% | 4 |
| CARRY | +1.047% | 35 |
| GOLD | -0.905% | 18 |
| ON | +0.607% | 7 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 373.02** | trading days used 20/31 | leverage now 75.1x (cap 91)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-31 00:43 | B | 76.7 | 0.356 | -0.00333 | 342.74 | 311.55 | B 12-30 15:30 |
| 12-31 20:22 | ON | 62.4 | 0.639 | -0.00254 | 311.55 | 280.04 | night 2026-12-30 |
| 12-31 20:22 | GOLD | 70.2 | 0.272 | 0.01773 | 280.04 | 374.78 | night 2026-12-30 |
| 12-31 20:22 | B | 76.7 | 0.356 | 0.00256 | 374.78 | 401.01 | B 12-31 11:00 |
| 12-31 20:22 | B | 76.7 | 0.356 | 0.00187 | 401.01 | 421.47 | B 12-31 11:30 |
| 12-31 20:22 | B | 76.7 | 0.356 | -0.00036 | 421.47 | 417.32 | B 12-31 12:00 |
| 12-31 20:22 | B | 76.7 | 0.356 | 0.00242 | 417.32 | 444.88 | B 12-31 12:30 |
| 12-31 20:22 | B | 76.7 | 0.356 | -0.00012 | 444.88 | 443.45 | B 12-31 13:00 |
| 12-31 20:22 | B | 76.7 | 0.356 | -0.00206 | 443.45 | 418.54 | B 12-31 13:30 |
| 12-31 20:22 | B | 76.7 | 0.356 | 0.0001 | 418.54 | 419.67 | B 12-31 14:00 |
| 12-31 20:22 | B | 76.7 | 0.356 | -0.00244 | 419.67 | 391.64 | B 12-31 15:00 |
| 01-01 01:00 | B | 76.7 | 0.356 | -0.00174 | 391.64 | 373.02 | B 12-31 15:30 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-31 | state running  | equity **EUR 400.00**


18 days: doubled 11%, ended below 100 11%, no-trade/flat 78%

```
   started   result  equity
2026-12-16  DOUBLED  800.00
2026-12-17 day over  400.00
2026-12-18 day over  400.00
2026-12-21 day over  148.36
2026-12-22 day over  343.56
2026-12-23 day over  400.00
2026-12-24 day over  400.00
2026-12-28 day over  545.94
2026-12-29 day over  437.10
2026-12-30 day over    2.65
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-30     ON  0.000464 raw +0.1196% exit 28056.25
2026-12-30   GOLD  0.000035               raw +0.0174%
2026-12-30  TREND  0.000000            pos BTC 0 ETH 0
2026-12-30  CARRY  0.000440              raw +0.01465%
2026-12-30      B -0.001215      raw -0.1940% trades 4
2026-12-31     ON -0.000984 raw -0.2536% exit 27730.75
2026-12-31   GOLD  0.003545               raw +1.7725%
2026-12-31  TREND  0.000000            pos BTC 0 ETH 0
2026-12-31  CARRY  0.000725              raw +0.02417%
2026-12-31      B  0.000141      raw +0.0225% trades 2
```
