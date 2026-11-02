# Phase 2 go / no-go: bank_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 46 rows, expected exactly 10000
- D2 seed 1: 39 rows, expected exactly 10000
- D2 seed 2: 109 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/bank_n6000.yaml` (sha256 `ec34a3a4138eb764…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 46 rows, expected exactly 10000
  - D2 seed 1: 39 rows, expected exactly 10000
  - D2 seed 2: 109 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0069 | True |  |
| C s0 | 10000 | 0.0108 | True |  |
| D1 s0 | 10000 | 0.0076 | True |  |
| D2 s0 | 46 | 0.0076 | True |  |
| D3 s0 | 10000 | 0.0076 | True |  |
| B s1 | 10000 | 0.0191 | True |  |
| C s1 | 10000 | 0.0119 | True |  |
| D1 s1 | 10000 | 0.0209 | True |  |
| D2 s1 | 39 | 0.0209 | True |  |
| D3 s1 | 10000 | 0.0209 | True |  |
| B s2 | 10000 | 0.0069 | True |  |
| C s2 | 10000 | 0.0100 | True |  |
| D1 s2 | 10000 | 0.0067 | True |  |
| D2 s2 | 109 | 0.0067 | True |  |
| D3 s2 | 10000 | 0.0067 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0199 | 0.0102 | 0.9135 | 0.0168 | - | - | - |
| B s0 | 0.1988 | 0.0528 | 0.0150 | 0.1492 | 0.6687 | 0.0001 | 0.0998 |
| C s0 | 0.1773 | 0.0522 | 0.1122 | 0.1657 | 0.6417 | 0.0000 | 0.0867 |
| D1 s0 | 0.1954 | 0.0557 | 0.0173 | 0.1518 | 0.6625 | 0.0000 | 0.0993 |
| D2 s0 | 0.1582 | 0.0366 | 0.0000 | 0.2021 | 0.5940 | 0.0000 | 0.1481 |
| D3 s0 | 0.0412 | 0.0281 | 0.8290 | 0.1312 | 0.6343 | 0.0000 | 0.1304 |
| floor s1 | 0.0246 | 0.0075 | 0.9399 | 0.0222 | - | - | - |
| B s1 | 0.1473 | 0.0824 | 0.1097 | 0.1377 | 0.6635 | 0.0001 | 0.0839 |
| C s1 | 0.1291 | 0.0855 | 0.2498 | 0.1485 | 0.6824 | 0.0003 | 0.1010 |
| D1 s1 | 0.1518 | 0.0844 | 0.1245 | 0.1327 | 0.6590 | 0.0001 | 0.0838 |
| D2 s1 | 0.2095 | 0.0008 | 0.0000 | 0.1912 | 0.5910 | 0.0000 | 0.1310 |
| D3 s1 | 0.0336 | 0.0100 | 0.9492 | 0.1246 | 0.6591 | 0.0002 | 0.1514 |
| floor s2 | 0.0224 | 0.0084 | 0.9182 | 0.0293 | - | - | - |
| B s2 | 0.1347 | 0.0597 | 0.0690 | 0.1550 | 0.6705 | 0.0000 | 0.0868 |
| C s2 | 0.1119 | 0.0694 | 0.1754 | 0.1532 | 0.6857 | 0.0000 | 0.0964 |
| D1 s2 | 0.1398 | 0.0607 | 0.0541 | 0.1524 | 0.6710 | 0.0000 | 0.0878 |
| D2 s2 | 0.1266 | -0.0005 | 0.0000 | 0.1638 | 0.5924 | 0.0000 | 0.0850 |
| D3 s2 | 0.0409 | 0.0260 | 0.8307 | 0.1518 | 0.6597 | 0.0002 | 0.0892 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9951 | - | - | - | - | - |
| D2 s0 | - | 0.0015 | 652.1739 | 0.0086 | 58 | - |
| D3 s0 | - | - | - | 0.0086 | 58 | 0.7999 |
| D1 s1 | 0.9980 | - | - | - | - | - |
| D2 s1 | - | 0.0013 | 769.2308 | 0.0276 | 13 | - |
| D3 s1 | - | - | - | 0.0276 | 13 | 0.4802 |
| D1 s2 | 0.9945 | - | - | - | - | - |
| D2 s2 | - | 0.0036 | 275.2294 | 0.0366 | 54 | - |
| D3 s2 | - | - | - | 0.0366 | 54 | 0.5787 |

## Conditions

Not evaluated: a precondition failed.

