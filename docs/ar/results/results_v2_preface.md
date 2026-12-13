## The short answer (v2: the professor's two suggestions, on Adult)

All numbers are **ACTUAL**, means over seeds 0 / 1 / 2, model setting, read from
`runs/<dataset>/phase1/scores/<table>_s<seed>/summary.json`. `adult` is the original
experiment (1,000 rows + 5,000 SMOTE rows, tagged `results-v1-adult-bank`). `adult_n6000` is the
new arm: 6,000 real rows and no SMOTE, the same sealed test split (byte-identical `test.csv`).

| | adult (1,000 + SMOTE) | adult_n6000 (6,000 real, no SMOTE) |
|---|---:|---:|
| real training rows (the floor), target wMAE | 0.035 | **0.020** |
| A: GReaT | 0.043 | 0.049 |
| B: ReTabSyn DPO | 0.127 | 0.105 |
| B, hardened soft rules | 16% | **22%** |
| C: calibration DPO on all target rules | 0.076 (closes 52% of B's gap) | 0.077 (closes **33%**) |
| C_top20: the same, raked on 20 rules | – | 0.069 (closes **43%**) |
| D3: post-hoc raking of B | 0.036 (99%) | 0.027 (92%) |

1. **DPO's damage is not a SMOTE or small-data artifact.**
   - With 6,000 real rows and no SMOTE, B is 5× the floor (0.105 against 0.020). On Adult it was 3.6×.
   - B hardens more soft rules than before: 22% against 16%.
   - The professor's suggestion makes the main finding stronger.
2. **The yardstick got stricter, and A no longer sits on it.**
   - The floor drops from 0.035 to 0.020.
   - A's own error barely moves (0.043 → 0.049), so A is now 2.4× the floor instead of 1.2×.
   - Every "gap closed" percentage is relative to a different floor and a different rule set than on `adult`. Compare the two columns with that in mind.
3. **With all 151-229 target rules, C repairs less: 33% (20 / 32 / 47%).**
   - The re-weighting it learns from becomes extreme. On seeds 0 and 2 only 12% and 8% of B's pool effectively counts, 12 and 24 rules cannot be reached at all, and 2,093 and 1,178 of the 12,000 pairs hit the size cap (`runs/adult_n6000/phase2/s*/C/pair_stats.json`).
   - Seed 2 is the exception to that story: it has the most extreme weights and the best C-all repair (47%). So this explanation is partial.
4. **C_top20 is the better version at 6,000 rows, but not on every count.**

   | | B | C | C_top20 |
   |---|---:|---:|---:|
   | target gap closed (per seed) | – | 20 / 32 / 47% | 45 / 45 / 38% |
   | target exaggeration (floor +0.012) | +0.041 | +0.068 | +0.033 |
   | exception retention (floor 0.956) | 0.622 | 0.602 | 0.739 |
   | held-out gap closed | – | 27% | 24% |
   | hardened soft rules | 22% | 18% | 18% |

   - **Target gap:** C_top20 closes more on seeds 0 and 1 and less on seed 2. Its seed spread is much narrower.
   - **Exaggeration:** C over-strengthens the associations beyond B; C_top20 does not.
   - **Exceptions:** C_top20 keeps the most real exceptions of the three.
   - **Held-out rules and hardening:** about the same for both.
5. **D3 is still closest on target rules (92%) but breaks the held-out rules on seed 2.** Its held-out error there is 0.199 against B's 0.108 (closed −106%), so its mean held-out gap closed is −9%.
6. **Utility and format.**
   - Primary utility: B 0.840, C 0.828, C_top20 0.830. Both C versions give up about 0.01 AUROC.
   - Parse failures are far lower than on `adult`: B 2.0% (was 10.0%), C and C_top20 0.7%. Every table is below the 5% precondition.
7. **Privacy.** A's median DCR (0.186) equals the real hold-out's (0.182-0.187). B moves toward the training rows (0.085), and C (0.091) and C_top20 (0.093) do not move further.
8. **Gate notes (checks, not deciders):**
   - **Gate 2: GO**, the first GO in this project. Conditions (a) and (b) hold in every seed, and B's wMAE is at least A's + 0.02 in every seed, so ReTabSyn's DPO itself distorts association strength. On `adult`, B's parse failures had stopped it at the precondition (`results/ar/adult_n6000/gate2.json`).
   - **Lever check: escalate**, from seed 0 only. 54% of B's weighted gap sits in "mix" rules (another column nearly fixes the consequent), against the 50% line; seeds 1 and 2 are below it. On `adult` it was 46% (`results/ar/adult_n6000/phase2/lever_check.json`).
   - **Go/no-go: STOP, precondition failed.** D2 keeps only 103 / 385 / 125 rows of 10,000, and the lever check escalated (`results/ar/adult_n6000/phase2/gonogo.json`).
   - None of these stopped a stage.


## Bank, the same experiment (v2)

ACTUAL, means over seeds 0 / 1 / 2, model setting. `bank` is the original (1,000 rows + 5,000 SMOTE
rows); `bank_n6000` has 6,000 real rows and no SMOTE, with the same sealed test split (byte-identical `test.csv`).

| | bank (1,000 + SMOTE) | bank_n6000 (6,000 real, no SMOTE) |
|---|---:|---:|
| real training rows (the floor), target wMAE | 0.047 | **0.022** |
| A: GReaT | 0.046 | 0.033 |
| B: ReTabSyn DPO | 0.144 | **0.160** |
| B, hardened soft rules | 27% | **49%** |
| B, exception retention (floor 0.842 / 0.924) | 0.236 | **0.065** |
| C: calibration DPO on all target rules | 0.094 (closes 55%) | 0.139 (closes **16%**) |
| C_top20 | – | 0.126 (closes **26%**) |
| D3: post-hoc raking of B | 0.052 (96%) | 0.039 (88%) |

1. **On Bank, DPO's damage grows with real data.**
   - B is 7.3× the floor; on `bank` it was 3.1×.
   - It hardens half of the soft rules (49%).
   - It keeps only 6.5% of the real exceptions. A keeps all of them (1.019).
   - So the SMOTE rows were, if anything, softening the damage here.
2. **C repairs little of it: 16% (12 / 15 / 20%). C_top20 does better on every seed: 26% (19 / 26 / 32%).**
   - Neither moves the held-out rules (C −7%, C_top20 +1%), the exaggeration (B +0.065, C +0.069, C_top20 +0.065) or the exceptions (C 0.179, C_top20 0.185).
3. **Why C struggles here: B's samples hardly contain the rows C would need.**
   - Raking B's 30,000-row pool on all 244-285 target rules leaves 0.9 / 2.8 / 3.7% of it effectively counting, with 13-58 rules unreachable and 2,406-7,493 of the 12,000 pairs capped.
   - Even 20 rules leave only 4.4 / 5.8 / 15.7% (24-439 capped).
   - C learns from B's own rows, and B no longer writes the exceptions (`runs/bank_n6000/phase2/s*/{C,C_top20}/pair_stats.json`).
4. **D3 still reaches 88% on target rules, but only by reusing the few exception rows B did write.** 80 / 48 / 58% of its rows are duplicates, and held-out closes only 9% (`results/ar/bank_n6000/phase2/posthoc_efficiency.csv`).
5. **Utility is flat:** A 0.670, B 0.668, C 0.670, C_top20 0.668, D3 0.651; the real rows score 0.729.
6. **Privacy:** A's median DCR 0.195 is at the hold-out's (0.178-0.186); B 0.090, C 0.095, C_top20 0.099.
7. **Gate notes (checks, not deciders):**
   - Gate 2: STOP, precondition failed. A's model-setting parse failure is 7.0 / 7.1 / 7.3%, over 5%, as on `bank` (6.8%) (`results/ar/bank_n6000/gate2.json`).
   - Lever check: no escalation (mix share 0.001-0.003).
   - Go/no-go: STOP, precondition failed (D2 keeps 46 / 39 / 109 of 10,000 rows).
   - None of these stopped a stage.

## Across both datasets, in one paragraph

Without SMOTE and with six times the real data, ReTabSyn's DPO still damages the association rules on both datasets: B is 5× (Adult) and 7× (Bank) the real-data floor. The damage is not a SMOTE artifact. Training-time calibration repairs part of it: C closes 33% (Adult) and 16% (Bank). Aiming it at the 20 highest-leverage rules is better on target rules on both datasets: 43% and 26%, better on 2 of 3 Adult seeds and all 3 Bank seeds. On Adult it also keeps more exceptions and exaggerates less. It does not improve the held-out rules. Post-hoc raking (D3) stays closest on target rules, but it pays in duplicated rows and does poorly on held-out rules. At 6,000 rows C repairs less than it did at 1,000 rows (52% / 55%). The more rules there are and the harder B collapses, the less of B's own output C has to learn from.
