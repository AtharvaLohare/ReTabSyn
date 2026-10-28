# Post-hoc baselines D1, D2, D3: bank

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9957 | - | - | - | - | - |
| 0 | D2 | 62 | True | - | 0.0021 | 483.8710 | 0.0407 | 3 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0407 | 3 | 0.3622 |
| 1 | D1 | 10000 | False | 0.9931 | - | - | - | - | - |
| 1 | D2 | 164 | True | - | 0.0055 | 182.9268 | 0.1753 | 2 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.1753 | 2 | 0.2518 |
| 2 | D1 | 10000 | False | 0.9785 | - | - | - | - | - |
| 2 | D2 | 233 | True | - | 0.0078 | 128.7554 | 0.1483 | 1 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.1483 | 1 | 0.2764 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 88 | 3 | 0.0337 | 0.0001 |
| 1 | 77 | 2 | 0.0045 | 0.0001 |
| 2 | 85 | 1 | 0.0001 | 0.0001 |

