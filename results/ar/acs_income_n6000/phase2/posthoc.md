# Post-hoc baselines D1, D2, D3: acs_income_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 0 | D2 | 485 | True | - | 0.0162 | 61.8557 | 0.4030 | 1 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.4030 | 1 | 0.2313 |
| 1 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 1 | D2 | 425 | True | - | 0.0142 | 70.5882 | 0.2734 | 0 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.2734 | 0 | 0.2398 |
| 2 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 2 | D2 | 224 | True | - | 0.0075 | 133.9286 | 0.3323 | 0 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.3323 | 0 | 0.2113 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 86 | 1 | 0.0001 | 0.0001 |
| 1 | 59 | 0 | 0.0001 | 0.0001 |
| 2 | 92 | 0 | 0.0165 | 0.0001 |

