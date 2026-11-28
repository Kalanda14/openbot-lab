"""Step 8 (PRE-REGISTERED 2026-11-28 before any result): is there a stronger edge hiding in our OWN sleeves?
Idea: sleeve (factor) momentum (Gupta-Kelly 2019, Ehsani-Linnainmaa 2022): sleeves that earned over the last L days
keep earning. For each sleeve c in B, ON, TREND (vol-managed, new book, futures costs): signal_t = sum(sleeve, t-L..t-1)
> 0. Rules: 'off' = weight 1 if signal else 0; 'half' = 1 if signal else 0.5. L in {63, 126, 252}. 6 variants x 3
sleeves = 18. Train 2017-09..2021, test 2022..2026-11. Pick per sleeve = best TRAIN book-Sharpe gain; PASS only if the
picked variant also gains >= +0.10 book Sharpe in test. Book = sum of sleeves (weights unchanged)."""
import sys; sys.path.insert(0, "/Users/churchxelachurchxela/Projects/openbot-lab/audit2")
from lib3 import *
X = AL.ext_index(); bk = book("real"); Pd = pd.DataFrame({c: bk["P"][c] for c in ("B", "ON", "TREND")}, index=X)["2017-09":]
tr = Pd.index < "2022"; te = ~tr
base = Pd.sum(1); print(f"base book Sharpe train {sh(base[tr]):.2f} test {sh(base[te]):.2f}")
tried = 0
for c in Pd:
    rows = []
    for L in (63, 126, 252):
        sig = (Pd[c].rolling(L, min_periods=L // 2).sum().shift(1) > 0)
        for rule, lo in (("off", 0.0), ("half", 0.5)):
            tried += 1
            x = Pd.copy(); x[c] = Pd[c] * np.where(sig, 1.0, lo); b = x.sum(1)
            rows.append((L, rule, sh(b[tr]) - sh(base[tr]), sh(b[te]) - sh(base[te]), sig[te].mean()))
    D = pd.DataFrame(rows, columns=["L", "rule", "train_gain", "test_gain", "test_on_share"])
    p = D.loc[D.train_gain.idxmax()]
    print(f"{c}: " + " | ".join(f"L{r.L} {r.rule}: {r.train_gain:+.2f}/{r.test_gain:+.2f}" for r in D.itertuples()))
    print(f"   PICK {c} L{p.L} {p.rule}: train {p.train_gain:+.2f}, test {p.test_gain:+.2f} -> {'PASS' if p.test_gain >= 0.10 and p.train_gain > 0 else 'FAIL'}")
print("variants tried:", tried)
