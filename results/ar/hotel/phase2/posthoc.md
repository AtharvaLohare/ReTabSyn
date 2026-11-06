# Post-hoc baselines D1, D2, D3: hotel

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9911 | - | - | - | - | - |
| 0 | D2 | 30 | True | - | 0.0010 | 1000.0000 | 0.0091 | 33 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.0091 | 33 | 0.5529 |
| 1 | D1 | 10000 | False | 0.9990 | - | - | - | - | - |
| 1 | D2 | 52 | True | - | 0.0017 | 576.9231 | 0.0270 | 50 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.0270 | 50 | 0.5027 |
| 2 | D1 | 10000 | False | 1.0000 | - | - | - | - | - |
| 2 | D2 | 118 | True | - | 0.0039 | 254.2373 | 0.0649 | 25 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.0649 | 25 | 0.3611 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 165 | 33 | 0.0201 | 0.0001 |
| 1 | 222 | 50 | 0.2334 | 0.0001 |
| 2 | 144 | 25 | 0.1696 | 0.0001 |

