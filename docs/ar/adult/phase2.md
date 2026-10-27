# Phase 2 go / no-go: adult

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- B seed 0: parse-failure rate 0.0679 is not below 0.05
- C seed 0: parse-failure rate 0.0649 is not below 0.05
- D2 seed 0: 174 rows, expected exactly 10000
- D2 seed 0: parse-failure rate 0.0693 is not below 0.05
- D3 seed 0: parse-failure rate 0.0693 is not below 0.05
- B seed 1: parse-failure rate 0.1454 is not below 0.05
- C seed 1: parse-failure rate 0.1419 is not below 0.05
- D2 seed 1: 149 rows, expected exactly 10000
- D2 seed 1: parse-failure rate 0.1451 is not below 0.05
- D3 seed 1: parse-failure rate 0.1451 is not below 0.05
- B seed 2: parse-failure rate 0.0868 is not below 0.05
- C seed 2: parse-failure rate 0.0772 is not below 0.05
- D2 seed 2: 165 rows, expected exactly 10000
- D2 seed 2: parse-failure rate 0.0877 is not below 0.05
- D3 seed 2: parse-failure rate 0.0877 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/adult.yaml` (sha256 `3b348862e661b136…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - B seed 0: parse-failure rate 0.0679 is not below 0.05
  - C seed 0: parse-failure rate 0.0649 is not below 0.05
  - D2 seed 0: 174 rows, expected exactly 10000
  - D2 seed 0: parse-failure rate 0.0693 is not below 0.05
  - D3 seed 0: parse-failure rate 0.0693 is not below 0.05
  - B seed 1: parse-failure rate 0.1454 is not below 0.05
  - C seed 1: parse-failure rate 0.1419 is not below 0.05
  - D2 seed 1: 149 rows, expected exactly 10000
  - D2 seed 1: parse-failure rate 0.1451 is not below 0.05
  - D3 seed 1: parse-failure rate 0.1451 is not below 0.05
  - B seed 2: parse-failure rate 0.0868 is not below 0.05
  - C seed 2: parse-failure rate 0.0772 is not below 0.05
  - D2 seed 2: 165 rows, expected exactly 10000
  - D2 seed 2: parse-failure rate 0.0877 is not below 0.05
  - D3 seed 2: parse-failure rate 0.0877 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0679 | True |  |
| C s0 | 10000 | 0.0649 | True |  |
| D1 s0 | 10000 | 0.0693 | True |  |
| D2 s0 | 174 | 0.0693 | True |  |
| D3 s0 | 10000 | 0.0693 | True |  |
| B s1 | 10000 | 0.1454 | True |  |
| C s1 | 10000 | 0.1419 | True |  |
| D1 s1 | 10000 | 0.1451 | True |  |
| D2 s1 | 149 | 0.1451 | True |  |
| D3 s1 | 10000 | 0.1451 | True |  |
| B s2 | 10000 | 0.0868 | True |  |
| C s2 | 10000 | 0.0772 | True |  |
| D1 s2 | 10000 | 0.0877 | True |  |
| D2 s2 | 165 | 0.0877 | True |  |
| D3 s2 | 10000 | 0.0877 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0295 | 0.0119 | 1.0152 | 0.0292 | - | - | - |
| B s0 | 0.1464 | 0.0254 | 0.8209 | 0.1205 | 0.8285 | 0.0000 | 0.1756 |
| C s0 | 0.1581 | 0.0137 | 0.7744 | 0.1167 | 0.8308 | 0.0000 | 0.1812 |
| D1 s0 | 0.1402 | 0.0319 | 0.7489 | 0.1132 | 0.8331 | 0.0000 | 0.1783 |
| D2 s0 | 0.0877 | 0.0463 | 0.5600 | 0.1302 | 0.7873 | 0.0000 | 0.1470 |
| D3 s0 | 0.0343 | 0.0151 | 0.9660 | 0.0659 | 0.8244 | 0.0000 | 0.1950 |
| floor s1 | 0.0348 | 0.0160 | 0.9296 | 0.0409 | - | - | - |
| B s1 | 0.1377 | 0.1244 | 0.1584 | 0.1762 | 0.8289 | 0.0000 | 0.1451 |
| C s1 | 0.1345 | 0.1255 | 0.1518 | 0.1709 | 0.8357 | 0.0000 | 0.1416 |
| D1 s1 | 0.1374 | 0.1242 | 0.1618 | 0.1853 | 0.8250 | 0.0000 | 0.1452 |
| D2 s1 | 0.0829 | 0.0368 | 0.7803 | 0.0799 | 0.7883 | 0.0000 | 0.1657 |
| D3 s1 | 0.0344 | 0.0163 | 0.9658 | 0.0636 | 0.8092 | 0.0000 | 0.1764 |
| floor s2 | 0.0393 | 0.0109 | 0.8968 | 0.0514 | - | - | - |
| B s2 | 0.0981 | 0.0735 | 0.5492 | 0.1405 | 0.8206 | 0.0001 | 0.1944 |
| C s2 | 0.0971 | 0.0771 | 0.5017 | 0.1354 | 0.8183 | 0.0002 | 0.1897 |
| D1 s2 | 0.1026 | 0.0790 | 0.5168 | 0.1489 | 0.8137 | 0.0002 | 0.1903 |
| D2 s2 | 0.0523 | 0.0060 | 0.9428 | 0.1819 | 0.7971 | 0.0000 | 0.2425 |
| D3 s2 | 0.0387 | 0.0091 | 0.8809 | 0.0931 | 0.8056 | 0.0004 | 0.2134 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9957 | - | - | - | - | - |
| D2 s0 | - | 0.0058 | 172.4138 | 0.1403 | 4 | - |
| D3 s0 | - | - | - | 0.1403 | 4 | 0.2671 |
| D1 s1 | 0.9992 | - | - | - | - | - |
| D2 s1 | - | 0.0050 | 201.3423 | 0.1376 | 2 | - |
| D3 s1 | - | - | - | 0.1376 | 2 | 0.2759 |
| D1 s2 | 0.9988 | - | - | - | - | - |
| D2 s2 | - | 0.0055 | 181.8182 | 0.1764 | 3 | - |
| D3 s2 | - | - | - | 0.1764 | 3 | 0.2681 |

## Conditions

Not evaluated: a precondition failed.

