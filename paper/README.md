# Paper bot scoreboard (fake money, started 2026-11-27)

days: 15 | book return: +0.03% | Sharpe so far: +0.13 (needs months to mean anything)

| sleeve | total return contribution | days |
|---|---|---|
| B | +0.000% | 0 |
| CARRY | +0.383% | 15 |
| GOLD | -0.432% | 8 |
| ON | +0.084% | 2 |
| TREND | +0.000% | 0 |

## Month challenge (fake EUR400 -> EUR700 in 31 trading days)

RUNNING #1 since 2026-11-27 | equity **EUR 333.31** | trading days used 8/31 | leverage now 58.2x (cap 78)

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

## Day-800 bot (fake EUR400 -> EUR800 in one day, high risk)

attempt from 2026-12-09 | state running  | equity **EUR 400.00**


7 days: doubled 14%, ended below 100 14%, no-trade/flat 71%

```
   started   result  equity
2026-11-27 day over   400.0
2026-11-30 day over   400.0
2026-12-02 day over   400.0
2026-12-03 day over   400.0
2026-12-04     bust     0.0
2026-12-07  DOUBLED   800.0
2026-12-08 day over   400.0
```

last 10 ledger rows:

```
      date sleeve       ret                  note
2026-12-08  CARRY  0.001145         raw +0.03817%
2026-12-09  TREND  0.000000       pos BTC 0 ETH 0
2026-12-09  CARRY -0.000383         raw -0.01276%
2026-12-09   GOLD  0.001192          raw +0.5958%
2026-12-09      B  0.000000 raw +0.0000% trades 0
2026-12-10  TREND  0.000000       pos BTC 0 ETH 0
2026-12-10  CARRY  0.000699         raw +0.02330%
2026-12-11   GOLD -0.006443          raw -3.2216%
2026-12-11  TREND  0.000000       pos BTC 0 ETH 0
2026-12-11  CARRY -0.000941         raw -0.03137%
```
