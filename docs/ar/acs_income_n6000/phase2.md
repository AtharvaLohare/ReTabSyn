# Phase 2 go / no-go: acs_income_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 485 rows, expected exactly 10000
- D2 seed 1: 425 rows, expected exactly 10000
- D2 seed 2: 224 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/acs_income_n6000.yaml` (sha256 `c124e8d4182ad4c0…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 485 rows, expected exactly 10000
  - D2 seed 1: 425 rows, expected exactly 10000
  - D2 seed 2: 224 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0009 | True |  |
| C s0 | 10000 | 0.0016 | True |  |
| D1 s0 | 10000 | 0.0006 | True |  |
| D2 s0 | 485 | 0.0006 | True |  |
| D3 s0 | 10000 | 0.0006 | True |  |
| B s1 | 10000 | 0.0007 | True |  |
| C s1 | 10000 | 0.0014 | True |  |
| D1 s1 | 10000 | 0.0006 | True |  |
| D2 s1 | 425 | 0.0006 | True |  |
| D3 s1 | 10000 | 0.0006 | True |  |
| B s2 | 10000 | 0.0009 | True |  |
| C s2 | 10000 | 0.0023 | True |  |
| D1 s2 | 10000 | 0.0009 | True |  |
| D2 s2 | 224 | 0.0009 | True |  |
| D3 s2 | 10000 | 0.0009 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0154 | 0.0008 | 0.9825 | 0.0126 | - | - | - |
| B s0 | 0.1525 | 0.0763 | 0.5703 | 0.0684 | 0.7813 | 0.1511 | 0.0398 |
| C s0 | 0.0619 | 0.0413 | 0.8438 | 0.0642 | 0.7784 | 0.1376 | 0.0428 |
| D1 s0 | 0.1480 | 0.0754 | 0.5672 | 0.0672 | 0.7793 | 0.1486 | 0.0399 |
| D2 s0 | 0.0558 | 0.0084 | 0.9783 | 0.0798 | 0.7485 | 0.1505 | 0.0385 |
| D3 s0 | 0.0248 | 0.0015 | 0.9864 | 0.0645 | 0.7717 | 0.1367 | 0.0492 |
| floor s1 | 0.0189 | 0.0159 | 0.9662 | 0.0113 | - | - | - |
| B s1 | 0.1395 | 0.1311 | 0.0801 | 0.1160 | 0.7720 | 0.1531 | 0.0417 |
| C s1 | 0.0916 | 0.0875 | 0.3986 | 0.1022 | 0.7765 | 0.1278 | 0.0431 |
| D1 s1 | 0.1466 | 0.1303 | 0.1103 | 0.1117 | 0.7741 | 0.1456 | 0.0417 |
| D2 s1 | 0.0677 | -0.0039 | 1.1462 | 0.0859 | 0.7620 | 0.1247 | 0.0431 |
| D3 s1 | 0.0216 | 0.0094 | 0.9951 | 0.0765 | 0.7768 | 0.1244 | 0.0510 |
| floor s2 | 0.0159 | 0.0031 | 0.9729 | 0.0157 | - | - | - |
| B s2 | 0.1153 | 0.0868 | 0.5554 | 0.1065 | 0.7706 | 0.1706 | 0.0385 |
| C s2 | 0.0366 | 0.0299 | 0.8174 | 0.1259 | 0.7693 | 0.1675 | 0.0385 |
| D1 s2 | 0.1078 | 0.0799 | 0.5708 | 0.1194 | 0.7747 | 0.1747 | 0.0332 |
| D2 s2 | 0.0806 | -0.0109 | 1.0169 | 0.1272 | 0.7553 | 0.1741 | 0.0328 |
| D3 s2 | 0.0168 | 0.0052 | 0.9473 | 0.1200 | 0.7688 | 0.1566 | 0.0385 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 1.0000 | - | - | - | - | - |
| D2 s0 | - | 0.0162 | 61.8557 | 0.4030 | 1 | - |
| D3 s0 | - | - | - | 0.4030 | 1 | 0.2313 |
| D1 s1 | 1.0000 | - | - | - | - | - |
| D2 s1 | - | 0.0142 | 70.5882 | 0.2734 | 0 | - |
| D3 s1 | - | - | - | 0.2734 | 0 | 0.2398 |
| D1 s2 | 0.9997 | - | - | - | - | - |
| D2 s2 | - | 0.0075 | 133.9286 | 0.3323 | 0 | - |
| D3 s2 | - | - | - | 0.3323 | 0 | 0.2113 |

## Conditions

Not evaluated: a precondition failed.

