# Post-hoc baselines D1, D2, D3: bank_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9951 | - | - | - | - | - |
| 0 | D2 | 46 | True | - | 0.0015 | 652.1739 | 0.0086 | 58 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0086 | 58 | 0.7999 |
| 1 | D1 | 10000 | False | 0.9980 | - | - | - | - | - |
| 1 | D2 | 39 | True | - | 0.0013 | 769.2308 | 0.0276 | 13 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0276 | 13 | 0.4802 |
| 2 | D1 | 10000 | False | 0.9945 | - | - | - | - | - |
| 2 | D2 | 109 | True | - | 0.0036 | 275.2294 | 0.0366 | 54 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0366 | 54 | 0.5787 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 285 | 58 | 0.0912 | 0.0001 |
| 1 | 244 | 13 | 0.2512 | 0.0001 |
| 2 | 258 | 54 | 0.0913 | 0.0001 |

