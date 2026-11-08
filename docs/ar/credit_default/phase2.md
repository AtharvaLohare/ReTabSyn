# Phase 2 go / no-go: credit_default

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 157 rows, expected exactly 10000
- D2 seed 1: 104 rows, expected exactly 10000
- D2 seed 2: 158 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/credit_default.yaml` (sha256 `fa802d8330a26b54…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 157 rows, expected exactly 10000
  - D2 seed 1: 104 rows, expected exactly 10000
  - D2 seed 2: 158 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0107 | True |  |
| C s0 | 10000 | 0.0086 | True |  |
| D1 s0 | 10000 | 0.0108 | True |  |
| D2 s0 | 157 | 0.0108 | True |  |
| D3 s0 | 10000 | 0.0108 | True |  |
| B s1 | 10000 | 0.0246 | True |  |
| C s1 | 10000 | 0.0179 | True |  |
| D1 s1 | 10000 | 0.0263 | True |  |
| D2 s1 | 104 | 0.0263 | True |  |
| D3 s1 | 10000 | 0.0263 | True |  |
| B s2 | 10000 | 0.0035 | True |  |
| C s2 | 10000 | 0.0038 | True |  |
| D1 s2 | 10000 | 0.0023 | True |  |
| D2 s2 | 158 | 0.0023 | True |  |
| D3 s2 | 10000 | 0.0023 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0399 | 0.0079 | 0.9563 | 0.0295 | - | - | - |
| B s0 | 0.0952 | 0.0898 | 0.4732 | 0.0918 | 0.6625 | 0.0235 | 0.1191 |
| C s0 | 0.1215 | 0.1189 | 0.3536 | 0.0961 | 0.6613 | 0.0276 | 0.0921 |
| D1 s0 | 0.0959 | 0.0908 | 0.4714 | 0.0915 | 0.6648 | 0.0230 | 0.1173 |
| D2 s0 | 0.0921 | -0.0065 | 0.9670 | 0.0943 | 0.6737 | 0.0382 | 0.3113 |
| D3 s0 | 0.0427 | 0.0077 | 0.9480 | 0.0481 | 0.6633 | 0.0163 | 0.2267 |
| floor s1 | 0.0332 | 0.0041 | 0.9697 | 0.0290 | - | - | - |
| B s1 | 0.1157 | 0.0995 | 0.3957 | 0.1075 | 0.6683 | 0.0207 | 0.1009 |
| C s1 | 0.1181 | 0.1163 | 0.2834 | 0.1090 | 0.6639 | 0.0232 | 0.0779 |
| D1 s1 | 0.1168 | 0.0986 | 0.3481 | 0.1057 | 0.6714 | 0.0174 | 0.1050 |
| D2 s1 | 0.1012 | -0.0127 | 1.0041 | 0.1213 | 0.6525 | 0.0096 | 0.3400 |
| D3 s1 | 0.0397 | 0.0022 | 0.9457 | 0.0614 | 0.6675 | 0.0218 | 0.2038 |
| floor s2 | 0.0325 | 0.0217 | 0.8393 | 0.0365 | - | - | - |
| B s2 | 0.1344 | 0.1322 | 0.2623 | 0.1426 | 0.6748 | 0.0251 | 0.0592 |
| C s2 | 0.1593 | 0.1567 | 0.1668 | 0.1618 | 0.6718 | 0.0320 | 0.0508 |
| D1 s2 | 0.1331 | 0.1302 | 0.2411 | 0.1422 | 0.6688 | 0.0244 | 0.0592 |
| D2 s2 | 0.0759 | 0.0390 | 0.6569 | 0.0959 | 0.6119 | 0.0127 | 0.1657 |
| D3 s2 | 0.0346 | 0.0257 | 0.8253 | 0.0581 | 0.6689 | 0.0251 | 0.2171 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9949 | - | - | - | - | - |
| D2 s0 | - | 0.0052 | 191.0828 | 0.0594 | 1 | - |
| D3 s0 | - | - | - | 0.0594 | 1 | 0.4513 |
| D1 s1 | 0.9990 | - | - | - | - | - |
| D2 s1 | - | 0.0035 | 288.4615 | 0.0489 | 4 | - |
| D3 s1 | - | - | - | 0.0489 | 4 | 0.4513 |
| D1 s2 | 0.9978 | - | - | - | - | - |
| D2 s2 | - | 0.0053 | 189.8734 | 0.0299 | 5 | - |
| D3 s2 | - | - | - | 0.0299 | 5 | 0.5522 |

## Conditions

Not evaluated: a precondition failed.

