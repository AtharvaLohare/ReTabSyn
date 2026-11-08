# Post-hoc baselines D1, D2, D3: hotel_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 0 | D2 | 26 | True | - | 0.0009 | 1153.8462 | 0.0091 | 105 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0091 | 105 | 0.5810 |
| 1 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 1 | D2 | 69 | True | - | 0.0023 | 434.7826 | 0.0089 | 62 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0089 | 62 | 0.8555 |
| 2 | D1 | 10000 | False | 0.9999 | - | - | - | - | - |
| 2 | D2 | 77 | True | - | 0.0026 | 389.6104 | 0.0245 | 54 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0245 | 54 | 0.6526 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 359 | 105 | 0.1588 | 0.0001 |
| 1 | 400 | 62 | 0.1659 | 0.0001 |
| 2 | 536 | 54 | 0.3428 | 0.0001 |

