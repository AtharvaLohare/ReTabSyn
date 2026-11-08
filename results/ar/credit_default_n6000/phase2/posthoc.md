# Post-hoc baselines D1, D2, D3: credit_default_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 0 | D2 | 48 | True | - | 0.0016 | 625.0000 | 0.0115 | 16 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0115 | 16 | 0.6474 |
| 1 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 1 | D2 | 64 | True | - | 0.0021 | 468.7500 | 0.0132 | 11 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0132 | 11 | 0.6517 |
| 2 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 2 | D2 | 68 | True | - | 0.0023 | 441.1765 | 0.0437 | 10 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0437 | 10 | 0.4421 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 515 | 16 | 0.1470 | 0.0001 |
| 1 | 473 | 11 | 0.1048 | 0.0001 |
| 2 | 375 | 10 | 0.0115 | 0.0001 |

