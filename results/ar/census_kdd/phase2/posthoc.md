# Post-hoc baselines D1, D2, D3: census_kdd

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9850 | - | - | - | - | - |
| 0 | D2 | 174 | True | - | 0.0058 | 172.4138 | 0.1350 | 6 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.1350 | 6 | 0.3455 |
| 1 | D1 | 10000 | False | 0.9969 | - | - | - | - | - |
| 1 | D2 | 180 | True | - | 0.0060 | 166.6667 | 0.1173 | 6 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.1173 | 6 | 0.3567 |
| 2 | D1 | 10000 | False | 0.9497 | - | - | - | - | - |
| 2 | D2 | 168 | True | - | 0.0056 | 178.5714 | 0.0499 | 4 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0499 | 4 | 0.4618 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 163 | 6 | 0.0030 | 0.0001 |
| 1 | 167 | 6 | 0.0410 | 0.0001 |
| 2 | 288 | 4 | 0.0851 | 0.0001 |

