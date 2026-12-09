# Paper bot scoreboard (fake money, started 2026-11-27)

days: 12 | book return: +0.62% | Sharpe so far: +4.04 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.000% | 0 |
| CARRY | +0.445% | 12 |
| GOLD | +0.093% | 6 |
| ON | +0.084% | 2 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 467.44** | trading days used 6/31 | leverage now 36.3x (cap 100)

| time UTC | sleeve | lev | expo | unit ret | before | after | note |
|---|---|---|---|---|---|---|---|
| 12-01 16:06 | GOLD | 41.9 | 0.243 | 0.00292 | 400.0 | 411.88 | night 2026-11-30 |
| 12-03 15:33 | GOLD | 41.9 | 0.243 | 0.02418 | 411.88 | 513.18 | night 2026-12-02 |
| 12-04 21:19 | GOLD | 41.9 | 0.243 | -0.00595 | 513.18 | 482.1 | night 2026-12-03 |
| 12-08 02:44 | ON | 33.6 | 0.571 | -0.00396 | 482.1 | 445.46 | night 2026-12-04 |
| 12-08 02:45 | GOLD | 41.9 | 0.243 | -0.00652 | 445.46 | 415.91 | night 2026-12-04 |
| 12-08 23:53 | ON | 33.6 | 0.571 | 0.00612 | 415.91 | 464.67 | night 2026-12-07 |
| 12-08 23:53 | GOLD | 41.9 | 0.243 | 0.00059 | 464.67 | 467.44 | night 2026-12-07 |

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-08 | state running  | equity **EUR 400.00**


6 days: doubled 17%, ended below 100 17%, no-trade/flat 67%

```
   started   result  equity
2026-11-27 day over   400.0
2026-11-30 day over   400.0
2026-12-02 day over   400.0
2026-12-03 day over   400.0
2026-12-04     bust     0.0
2026-12-07  DOUBLED   800.0
```

last 10 ledger rows:

```
      date sleeve       ret                       note
2026-12-07  TREND  0.000000            pos BTC 0 ETH 0
2026-12-07  CARRY -0.000508              raw -0.01694%
2026-12-07     ON -0.001538 raw -0.3965% exit 26820.25
2026-12-07   GOLD -0.001304               raw -0.6521%
2026-12-07      B  0.000000      raw +0.0000% trades 0
2026-12-08     ON  0.002373  raw +0.6116% exit 26653.0
2026-12-08   GOLD  0.000117               raw +0.0586%
2026-12-08      B  0.000000      raw +0.0000% trades 0
2026-12-08  TREND  0.000000            pos BTC 0 ETH 0
2026-12-08  CARRY  0.001145              raw +0.03817%
```
