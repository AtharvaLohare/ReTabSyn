# Post-hoc baselines D1, D2, D3: adult

Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from
that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).

Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).

## Efficiency (§7.5)

| seed | table | rows | short | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | D1 | 10000 | False | 0.9957 | - | - | - | - | - |
| 0 | D2 | 174 | True | - | 0.0058 | 172.4138 | 0.1403 | 4 | - |
| 0 | D3 | 10000 | False | - | - | - | 0.1403 | 4 | 0.2671 |
| 1 | D1 | 10000 | False | 0.9992 | - | - | - | - | - |
| 1 | D2 | 149 | True | - | 0.0050 | 201.3423 | 0.1376 | 2 | - |
| 1 | D3 | 10000 | False | - | - | - | 0.1376 | 2 | 0.2759 |
| 2 | D1 | 10000 | False | 0.9988 | - | - | - | - | - |
| 2 | D2 | 165 | True | - | 0.0055 | 181.8182 | 0.1764 | 3 | - |
| 2 | D3 | 10000 | False | - | - | - | 0.1764 | 3 | 0.2681 |

## Raking (§10.4)

A rule is *stuck* when its region in the pool has no rows with the consequent, or
none without it: raking cannot create rows that were never generated. Every rule
that is not stuck must end within the tolerance of its 1,000-row target.

| seed | target rules | stuck | max deviation (not stuck) | tolerance |
|---|---|---|---|---|
| 0 | 67 | 4 | 0.0083 | 0.0001 |
| 1 | 88 | 2 | 0.0400 | 0.0001 |
| 2 | 97 | 3 | 0.0254 | 0.0001 |

