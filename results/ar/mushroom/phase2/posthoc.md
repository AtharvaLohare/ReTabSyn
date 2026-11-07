# Post-hoc baselines D1, D2, D3: mushroom

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.4469 | - | - | - | - | - |
| 0 | D2 | 27 | True | - | 0.0009 | 1111.1111 | 0.0024 | 129 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0024 | 129 | 0.9534 |
| 1 | D1 | 10000 | False | 0.7406 | - | - | - | - | - |
| 1 | D2 | 21 | True | - | 0.0007 | 1428.5714 | 0.0021 | 76 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0021 | 76 | 0.9533 |
| 2 | D1 | 10000 | False | 0.6085 | - | - | - | - | - |
| 2 | D2 | 25 | True | - | 0.0008 | 1200.0000 | 0.0034 | 49 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0034 | 49 | 0.9446 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 952 | 129 | 0.6841 | 0.0001 |
| 1 | 861 | 76 | 0.7791 | 0.0001 |
| 2 | 988 | 49 | 0.4124 | 0.0001 |

