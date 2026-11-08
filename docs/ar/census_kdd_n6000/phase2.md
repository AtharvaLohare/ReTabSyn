# Phase 2 go / no-go: census_kdd_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 75 rows, expected exactly 10000
- D2 seed 1: 48 rows, expected exactly 10000
- D2 seed 2: 65 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/census_kdd_n6000.yaml` (sha256 `8265474062f50053…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 75 rows, expected exactly 10000
  - D2 seed 1: 48 rows, expected exactly 10000
  - D2 seed 2: 65 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0080 | True |  |
| C s0 | 10000 | 0.0023 | True |  |
| D1 s0 | 10000 | 0.0082 | True |  |
| D2 s0 | 75 | 0.0082 | True |  |
| D3 s0 | 10000 | 0.0082 | True |  |
| B s1 | 10000 | 0.0022 | True |  |
| C s1 | 10000 | 0.0049 | True |  |
| D1 s1 | 10000 | 0.0025 | True |  |
| D2 s1 | 48 | 0.0025 | True |  |
| D3 s1 | 10000 | 0.0025 | True |  |
| B s2 | 10000 | 0.0026 | True |  |
| C s2 | 10000 | 0.0011 | True |  |
| D1 s2 | 10000 | 0.0027 | True |  |
| D2 s2 | 65 | 0.0027 | True |  |
| D3 s2 | 10000 | 0.0027 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0167 | 0.0042 | 0.9728 | 0.0141 | - | - | - |
| B s0 | 0.1110 | 0.0798 | 0.3552 | 0.0915 | 0.7892 | 0.1136 | 0.1943 |
| C s0 | 0.1053 | 0.0981 | 0.3494 | 0.0945 | 0.7921 | 0.1091 | 0.1984 |
| D1 s0 | 0.1081 | 0.0802 | 0.3861 | 0.0909 | 0.7834 | 0.1162 | 0.1944 |
| D2 s0 | 0.1300 | 0.0026 | 0.8356 | 0.1249 | 0.6987 | 0.0400 | 1.4142 |
| D3 s0 | 0.0225 | 0.0064 | 0.9712 | 0.0631 | 0.7842 | 0.0824 | 0.3889 |
| floor s1 | 0.0167 | 0.0066 | 0.9685 | 0.0168 | - | - | - |
| B s1 | 0.1061 | 0.0297 | 0.7479 | 0.1281 | 0.7953 | 0.0796 | 0.3271 |
| C s1 | 0.0835 | 0.0684 | 0.5839 | 0.1012 | 0.7842 | 0.0837 | 0.4232 |
| D1 s1 | 0.1036 | 0.0362 | 0.6677 | 0.1242 | 0.7967 | 0.0812 | 0.3044 |
| D2 s1 | 0.1580 | -0.0035 | 0.7531 | 0.1540 | - | 0.0833 | 1.4142 |
| D3 s1 | 0.0204 | 0.0077 | 0.9805 | 0.0561 | 0.7407 | 0.0580 | 1.4143 |
| floor s2 | 0.0131 | 0.0034 | 0.9829 | 0.0144 | - | - | - |
| B s2 | 0.1029 | 0.0617 | 0.4501 | 0.1637 | 0.7848 | 0.1031 | 0.2083 |
| C s2 | 0.0869 | 0.0772 | 0.4444 | 0.1587 | 0.7591 | 0.1030 | 0.2083 |
| D1 s2 | 0.1009 | 0.0670 | 0.4550 | 0.1654 | 0.7874 | 0.1072 | 0.1944 |
| D2 s2 | 0.1416 | -0.0294 | 0.7599 | 0.1645 | 0.6724 | 0.0462 | 0.3056 |
| D3 s2 | 0.0194 | 0.0038 | 0.9582 | 0.1318 | 0.7549 | 0.0787 | 0.3506 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9984 | - | - | - | - | - |
| D2 s0 | - | 0.0025 | 400.0000 | 0.0343 | 7 | - |
| D3 s0 | - | - | - | 0.0343 | 7 | 0.4286 |
| D1 s1 | 0.9989 | - | - | - | - | - |
| D2 s1 | - | 0.0016 | 625.0000 | 0.0214 | 14 | - |
| D3 s1 | - | - | - | 0.0214 | 14 | 0.6257 |
| D1 s2 | 0.9995 | - | - | - | - | - |
| D2 s2 | - | 0.0022 | 461.5385 | 0.0282 | 15 | - |
| D3 s2 | - | - | - | 0.0282 | 15 | 0.5202 |

## Conditions

Not evaluated: a precondition failed.

