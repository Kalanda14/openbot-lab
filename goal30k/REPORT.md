# $30k in 12 months at +$100/mo (agent, 2026-11-28)
Answer: 80% NOT reachable. Best rule-legal plan: 57% backtest (full prop edge), 41% backtest (prop haircut 0.7), 13% cautious + haircut.
Why lower than before (32-36%):
1. Account limits (web, 2026): Tradeify max 5 funded per person/household (old 10-acct plan breaks terms); FundedNext 5 active; Apex 20/household but no full bots on funded.
2. Prop haircut k=0.7 on B edge (~$19.8/day/MNQ): every prop plan cautious 3-13% vs 19% no-prop.
3. Mixing firms worse (3-7%): same days, fail together, more fees.
4. Different strategy per prop account impossible: futures props must close before 17:00 ET halt, so ON/gold night cannot run there.
Best plan: own book cap45 + spread 12x + one Tradeify Select Flex eval at a time (3 MNQ eval, 1 funded, tp $500), max 5 funded, buy when $300 left after fee.
| case | P(30k) | end < $1,500 put in | end < $750 | median |
|---|---|---|---|---|
| backtest full prop | 57% | 7% | 4% | 30,001 |
| backtest haircut 0.7 | 41% | 8% | 6% | 25,407 |
| cautious haircut 0.7 | 13% | 29% | 14% | 4,299 |
Max goal at 80% (12 mo, +100/mo, cautious+haircut): ~$4,500 ($5k 77%, $7.5k 64%, $10k 48%, $20k 22%).
$30k at 80% needs ~$1,200/mo deposits (82%); $800/mo 67%, $1,000 75%. Or >24 mo at +100 (21 mo 51%, 24 mo 68-72%, weak windows).
Assumed: other firm rules, Tradeify fee $122 (at $174 list: 3% cautious), haircut size, own book Sharpe 1.2, 2-venue margin bot (not built), CFD terms.
Selection: 13 pre-registered plans (e1.md), ~25 setups total; 190 windows overlap heavily (~2-3 independent outcomes, +-10-15 pts); earlier tuning on same window -> still optimistic.
Files: lib.py, e1-e4 .py/.md/.out, check.py (commit 6bcbe13). Sources: tradeify.co funded trader agreement, helpfutures.fundednext.com, propvator.com (Apex), tradetanto.com.
