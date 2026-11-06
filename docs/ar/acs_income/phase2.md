# Phase 2 go / no-go: acs_income

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 508 rows, expected exactly 10000
- D2 seed 1: 1191 rows, expected exactly 10000
- D2 seed 2: 1878 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/acs_income.yaml` (sha256 `087e6dd46101413c…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 508 rows, expected exactly 10000
  - D2 seed 1: 1191 rows, expected exactly 10000
  - D2 seed 2: 1878 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0057 | True |  |
| C s0 | 10000 | 0.0039 | True |  |
| D1 s0 | 10000 | 0.0049 | True |  |
| D2 s0 | 508 | 0.0049 | True |  |
| D3 s0 | 10000 | 0.0049 | True |  |
| B s1 | 10000 | 0.0092 | True |  |
| C s1 | 10000 | 0.0058 | True |  |
| D1 s1 | 10000 | 0.0104 | True |  |
| D2 s1 | 1191 | 0.0104 | True |  |
| D3 s1 | 10000 | 0.0104 | True |  |
| B s2 | 10000 | 0.0086 | True |  |
| C s2 | 10000 | 0.0053 | True |  |
| D1 s2 | 10000 | 0.0077 | True |  |
| D2 s2 | 1878 | 0.0077 | True |  |
| D3 s2 | 10000 | 0.0077 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0491 | 0.0167 | 0.7984 | 0.0477 | - | - | - |
| B s0 | 0.1100 | 0.0777 | 0.2347 | 0.2120 | 0.7565 | 0.0375 | 0.1011 |
| C s0 | 0.0797 | 0.0332 | 0.5179 | 0.2072 | 0.7579 | 0.0363 | 0.1114 |
| D1 s0 | 0.1105 | 0.0654 | 0.1803 | 0.2110 | 0.7570 | 0.0419 | 0.0984 |
| D2 s0 | 0.0830 | -0.0008 | 0.6585 | 0.2115 | 0.7504 | 0.0413 | 0.1110 |
| D3 s0 | 0.0473 | 0.0156 | 0.8251 | 0.2123 | 0.7693 | 0.0437 | 0.1045 |
| floor s1 | 0.0260 | 0.0215 | 0.9864 | 0.0301 | - | - | - |
| B s1 | 0.1308 | 0.1303 | 0.5474 | 0.1128 | 0.7522 | 0.0345 | 0.0977 |
| C s1 | 0.0513 | 0.0511 | 0.8764 | 0.0920 | 0.7632 | 0.0374 | 0.1034 |
| D1 s1 | 0.1324 | 0.1310 | 0.5004 | 0.1069 | 0.7584 | 0.0383 | 0.0959 |
| D2 s1 | 0.0437 | 0.0434 | 0.8767 | 0.0994 | 0.7572 | 0.0462 | 0.0917 |
| D3 s1 | 0.0266 | 0.0157 | 0.9553 | 0.1013 | 0.7591 | 0.0421 | 0.0987 |
| floor s2 | 0.0229 | 0.0171 | 0.8937 | 0.0469 | - | - | - |
| B s2 | 0.1088 | 0.0887 | 0.2600 | 0.1015 | 0.7684 | 0.0717 | 0.0760 |
| C s2 | 0.0325 | 0.0249 | 0.6738 | 0.0832 | 0.7687 | 0.0582 | 0.0920 |
| D1 s2 | 0.1086 | 0.0862 | 0.2528 | 0.0869 | 0.7680 | 0.0650 | 0.0769 |
| D2 s2 | 0.0186 | 0.0078 | 0.8387 | 0.0717 | 0.7590 | 0.0692 | 0.0819 |
| D3 s2 | 0.0228 | 0.0140 | 0.8802 | 0.0721 | 0.7647 | 0.0673 | 0.0819 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 1.0000 | - | - | - | - | - |
| D2 s0 | - | 0.0169 | 59.0551 | 0.5246 | 0 | - |
| D3 s0 | - | - | - | 0.5246 | 0 | 0.1864 |
| D1 s1 | 0.9999 | - | - | - | - | - |
| D2 s1 | - | 0.0397 | 25.1889 | 0.7611 | 0 | - |
| D3 s1 | - | - | - | 0.7611 | 0 | 0.1820 |
| D1 s2 | 0.9995 | - | - | - | - | - |
| D2 s2 | - | 0.0626 | 15.9744 | 0.8093 | 0 | - |
| D3 s2 | - | - | - | 0.8093 | 0 | 0.1715 |

## Conditions

Not evaluated: a precondition failed.

