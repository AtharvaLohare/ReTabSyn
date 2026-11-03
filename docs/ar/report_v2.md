# Association-rule calibration in ReTabSyn: follow-up on the professor's feedback

Atharva Lohare · 3 November 2026 · branch `exp/ar-v2`

## Summary

We re-ran the full experiment on Adult and Bank with the two changes the professor suggested:
6,000 real training rows instead of 1,000 real + 5,000 SMOTE rows, and a version of our method
aimed at the 20 most important rules instead of all of them.

- **Main finding, now stronger:** ReTabSyn's DPO stage distorts association rules even without SMOTE. With 6,000 real rows its error is 5× (Adult) and 7× (Bank) that of the real training rows.
- **Our method still repairs part of the damage, and fewer rules work better.** Aiming at the top 20 rules repairs 43% (Adult) and 26% (Bank) of the damage, against 33% and 16% when aiming at all rules.
- **Limit found:** our method learns from the DPO model's own samples. When that model stops generating exceptions (Bank), there is little left to learn from.

All numbers are from real runs on the cluster, averaged over 3 seeds. The full tables are in `docs/ar/results_v2.md`.

## What was measured

A rule such as "married → male" holds in some share of real rows (here about 89%); the rest are legitimate exceptions. A good synthetic table should reproduce that share: not 100%, which erases the exceptions, and not 70%, which washes the association out. For every validated rule we compare its share in the synthetic table with its share in a sealed real test split. The **error** is the average gap, weighted by how many rows the rule covers.

The models compared:
- **A:** plain GReaT;
- **B:** ReTabSyn, which adds a DPO stage to GReaT;
- **C:** our calibration DPO, trained on top of B;
- **C_top20:** C aimed only at the 20 highest-leverage rules;
- **D3:** a post-hoc fix that resamples B's output.

The **floor** is the error of the real training rows themselves: the best any table built from them can expect.

## Results

Target-rule error, lower is better (mean over 3 seeds). The first two columns are each dataset's original setup (1,000 rows + SMOTE); "6,000" means 6,000 real rows and no SMOTE.

| | Adult, original | Adult, 6,000 | Bank, original | Bank, 6,000 |
|---|---:|---:|---:|---:|
| Real training rows (floor) | 0.035 | 0.020 | 0.047 | 0.022 |
| A: GReaT | 0.043 | 0.049 | 0.046 | 0.033 |
| B: ReTabSyn DPO | 0.127 | 0.105 | 0.144 | 0.160 |
| C: our method, all rules | 0.076 | 0.077 | 0.094 | 0.139 |
| C_top20: our method, 20 rules | – | **0.069** | – | **0.126** |
| D3: post-hoc resampling | 0.036 | 0.027 | 0.052 | 0.039 |
| **Share of B's damage repaired by C** | 52% | 33% | 55% | 16% |
| **… by C_top20** | – | **43%** | – | **26%** |
| Soft rules made near-certain by B | 16% | 22% | 27% | 49% |
| Utility, mean AUROC (B / C / C_top20) | 0.826 / 0.814 / – | 0.840 / 0.828 / 0.830 | 0.681 / 0.676 / – | 0.668 / 0.670 / 0.668 |

## Findings

1. **The damage is not caused by SMOTE.** With 6,000 real rows, B still turns many soft rules into near-certain ones: 22% on Adult and 49% on Bank. On Bank it keeps only 7% of the real exceptions, while plain GReaT keeps all of them.
2. **Fewer rules help our method.** C_top20 beats C on 2 of 3 seeds on Adult and on all 3 seeds on Bank. On Adult it also exaggerates the associations less (+0.033 against +0.068) and keeps more exceptions (0.74 against 0.60, where 1.0 is perfect). Both versions cost about 0.01 AUROC.
3. **Why our method repairs less at 6,000 rows.**
   - There are many more rules (89-285 per seed, against 67-97).
   - The DPO model's output has collapsed so far that after re-weighting only 1-16% of its samples effectively count on Bank.
   - Our method learns from those samples, so the signal is thin.
4. **The post-hoc fix (D3) is closest on targeted rules, but it is not a model.** It resamples B's output: on Bank at 6,000 rows, 48-80% of its rows are duplicates. Like our method, it does poorly on the rules it was not aimed at.

## Honest limits

- Neither our method nor D3 reliably improves the held-out rules, the ones not targeted.
- At 6,000 rows the best achievable error halves, so "share repaired" is measured against a stricter target than at 1,000 rows.
- Gate notes, reported but not blocking:
  - Gate 2 is **GO** on Adult at 6,000 rows, the first GO in the project.
  - It reads STOP on Bank, because plain GReaT produces 7% malformed rows (the limit is 5%).
  - The final go/no-go reads STOP on both datasets, because one baseline (D2) keeps too few rows.

## The professor's three points

1. **6,000 real rows, no SMOTE:** done on both datasets. It strengthens the main claim.
2. **Fewer rules:** the top 20 rules by leverage improve our method on both datasets. Closed frequent itemsets were tested and not used: on our 500-row mining half they remove rules mostly by chance (a near-universal value happens to cover a small rule), not because those rules are weak or redundant.
3. **Where the metrics come from** (`docs/ar/research_spec.md` §9.1):
   - **Standard building blocks:** support, confidence, lift and leverage from association-rule mining (Agrawal et al. 1993; Brin et al. 1997; Piatetsky-Shapiro 1991); expected calibration error (Naeini et al. 2015); the calibration slope (Cox 1958); distance to closest record (Park et al. 2018).
   - **Our own construction:** weighted error over rule regions, exaggeration and exception retention. The closest theory is multicalibration (Hébert-Johnson et al. 2018).
   - **Closest prior work:** "Explain the Synth" (ACL 2026). It checks whether rules survive in synthetic data; we check whether their strength is right. A rule that goes from 89% to 100% survives, but all its exceptions are gone.

## Possible next steps

- Run the top-20 version on the original 1,000-row setup, reusing the existing models (6 GPU jobs), to see whether it also improves the first results.
- Give our method training rows that contain the exceptions B no longer generates, for example by mixing real rows into its training pairs. This is a method change, to be discussed first.
