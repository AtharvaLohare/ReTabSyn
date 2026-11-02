# Post-hoc baselines D1, D2, D3: adult_n6000

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9995 | - | - | - | - | - |
| 0 | D2 | 103 | True | - | 0.0034 | 291.2621 | 0.1158 | 12 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.1158 | 12 | 0.3349 |
| 1 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 1 | D2 | 385 | True | - | 0.0128 | 77.9221 | 0.4520 | 2 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.4520 | 2 | 0.2120 |
| 2 | D1 | 10000 | False | 0.9997 | - | - | - | - | - |
| 2 | D2 | 125 | True | - | 0.0042 | 240.0000 | 0.0807 | 24 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0807 | 24 | 0.3625 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 151 | 12 | 0.0575 | 0.0001 |
| 1 | 89 | 2 | 0.0001 | 0.0001 |
| 2 | 229 | 24 | 0.0356 | 0.0001 |

