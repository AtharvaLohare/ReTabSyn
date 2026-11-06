# Post-hoc baselines D1, D2, D3: acs_income

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 0 | D2 | 508 | True | - | 0.0169 | 59.0551 | 0.5246 | 0 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.5246 | 0 | 0.1864 |
| 1 | D1 | 10000 | False | 0.9999 | - | - | - | - | - |
| 1 | D2 | 1191 | True | - | 0.0397 | 25.1889 | 0.7611 | 0 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.7611 | 0 | 0.1820 |
| 2 | D1 | 10000 | False | 0.9995 | - | - | - | - | - |
| 2 | D2 | 1878 | True | - | 0.0626 | 15.9744 | 0.8093 | 0 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.8093 | 0 | 0.1715 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 34 | 0 | 0.0258 | 0.0001 |
| 1 | 20 | 0 | 0.0001 | 0.0001 |
| 2 | 21 | 0 | 0.0001 | 0.0001 |

