# audit2 (agent, 2026-11-28): weak points of the $10k-yr1 plan
Honest P($10k in yr1, $400 + $100/mo): central 34% (bootstrap 37%, 80% band 21-51%, 95% band 13-65%); 2023-06+ starts 14%;
full backtest edge (h=1) 59% (not 84%). 80% NOT reachable (0/200 bootstrap histories). lib3.py reproduces old 84/48 exactly.
Fixes (bt/caut points): 1 cautious shift measured over 2020-26 but 1.45 inside windows -> 0/-12. 2 "12 mo" was ~13 mo (Januaries
missing in stack4) + extra $100 deposit -> -3/0. 3 spread 12x impossible (same euros counted 3x; 24x per venue -> ~230 liq
triggers/yr) -> honest 1.25x: -17/-16; spread adds ~0. 4 rebuilt book on real CME 2017-09..2026-11 with Januaries, vol-managed,
ON after down day, TREND bug fixed; 9 independent years; vol management essential (38->16% without). 5 retail CFD costs never in
12-mo sim: -12 (futures-level 46%, CFD 34%, swap-free +5). 6 one coherent haircut h on all sleeves + prop: h .5 18%, .7 34%,
.85 47%, 1.0 59% (h .7 justified by Bayes shrink, deflated Sharpe, anomaly decay). 7 sizing grid 24 variants: nothing beats
Browne f1 cap45. 8 prop: no double counting / look-ahead; A2 +4 overall, -4 in 2023+; list fee -5. 10 sleeve momentum 18 variants
all fail. Gold night x0.5 + swap-free: 40% (bootstrap 45%), gold gain mostly 2024-26 rally.
Top levers: prove edge live (each 0.15 of h ~ +-13 pts), cut costs (futures vs CFD +12), more money/time (re-check with lib3).
Scripts: audit2/lib3.py, r0-r8 (commit 710dcab).
