# Post-hoc baselines D1, D2, D3: credit_default

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9949 | - | - | - | - | - |
| 0 | D2 | 157 | True | - | 0.0052 | 191.0828 | 0.0594 | 1 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0594 | 1 | 0.4513 |
| 1 | D1 | 10000 | False | 0.9990 | - | - | - | - | - |
| 1 | D2 | 104 | True | - | 0.0035 | 288.4615 | 0.0489 | 4 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0489 | 4 | 0.4513 |
| 2 | D1 | 10000 | False | 0.9978 | - | - | - | - | - |
| 2 | D2 | 158 | True | - | 0.0053 | 189.8734 | 0.0299 | 5 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0299 | 5 | 0.5522 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 471 | 1 | 0.0515 | 0.0001 |
| 1 | 294 | 4 | 0.0178 | 0.0001 |
| 2 | 455 | 5 | 0.0741 | 0.0001 |

