# Post-hoc baselines D1, D2, D3: census_kdd_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9984 | - | - | - | - | - |
| 0 | D2 | 75 | True | - | 0.0025 | 400.0000 | 0.0343 | 7 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0343 | 7 | 0.4286 |
| 1 | D1 | 10000 | False | 0.9989 | - | - | - | - | - |
| 1 | D2 | 48 | True | - | 0.0016 | 625.0000 | 0.0214 | 14 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0214 | 14 | 0.6257 |
| 2 | D1 | 10000 | False | 0.9995 | - | - | - | - | - |
| 2 | D2 | 65 | True | - | 0.0022 | 461.5385 | 0.0282 | 15 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0282 | 15 | 0.5202 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 241 | 7 | 0.1272 | 0.0001 |
| 1 | 476 | 14 | 0.0543 | 0.0001 |
| 2 | 473 | 15 | 0.2656 | 0.0001 |

