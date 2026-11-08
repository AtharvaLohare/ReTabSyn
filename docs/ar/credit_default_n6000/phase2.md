# Phase 2 go / no-go: credit_default_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 48 rows, expected exactly 10000
- D2 seed 1: 64 rows, expected exactly 10000
- D2 seed 2: 68 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/credit_default_n6000.yaml` (sha256 `f68f27930fd2a7a6…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 48 rows, expected exactly 10000
  - D2 seed 1: 64 rows, expected exactly 10000
  - D2 seed 2: 68 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0052 | True |  |
| C s0 | 10000 | 0.0098 | True |  |
| D1 s0 | 10000 | 0.0064 | True |  |
| D2 s0 | 48 | 0.0064 | True |  |
| D3 s0 | 10000 | 0.0064 | True |  |
| B s1 | 10000 | 0.0034 | True |  |
| C s1 | 10000 | 0.0074 | True |  |
| D1 s1 | 10000 | 0.0040 | True |  |
| D2 s1 | 64 | 0.0040 | True |  |
| D3 s1 | 10000 | 0.0040 | True |  |
| B s2 | 10000 | 0.0029 | True |  |
| C s2 | 10000 | 0.0019 | True |  |
| D1 s2 | 10000 | 0.0042 | True |  |
| D2 s2 | 68 | 0.0042 | True |  |
| D3 s2 | 10000 | 0.0042 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0204 | 0.0085 | 0.9644 | 0.0220 | - | - | - |
| B s0 | 0.1723 | 0.1685 | 0.1696 | 0.1767 | 0.7099 | 0.2560 | 0.0185 |
| C s0 | 0.1926 | 0.1871 | 0.1040 | 0.2114 | 0.7165 | 0.2698 | 0.0185 |
| D1 s0 | 0.1701 | 0.1659 | 0.1658 | 0.1782 | 0.7048 | 0.2541 | 0.0185 |
| D2 s0 | 0.1406 | 0.0952 | 0.0000 | 0.1868 | 0.6552 | 0.1042 | 0.0777 |
| D3 s0 | 0.0323 | 0.0183 | 0.9176 | 0.1137 | 0.6792 | 0.0910 | 0.0731 |
| floor s1 | 0.0193 | -0.0043 | 1.0286 | 0.0161 | - | - | - |
| B s1 | 0.1503 | 0.1202 | 0.2503 | 0.1637 | 0.6985 | 0.1661 | 0.0260 |
| C s1 | 0.1628 | 0.1460 | 0.1564 | 0.1964 | 0.6854 | 0.1894 | 0.0226 |
| D1 s1 | 0.1482 | 0.1182 | 0.2831 | 0.1616 | 0.7072 | 0.1626 | 0.0260 |
| D2 s1 | 0.1490 | -0.0138 | 0.7848 | 0.1643 | 0.6719 | 0.0156 | 0.3802 |
| D3 s1 | 0.0298 | 0.0101 | 0.9734 | 0.0575 | 0.6825 | 0.0876 | 0.1119 |
| floor s2 | 0.0220 | 0.0092 | 0.9313 | 0.0179 | - | - | - |
| B s2 | 0.1306 | 0.1140 | 0.3866 | 0.1410 | 0.6918 | 0.1762 | 0.0270 |
| C s2 | 0.1327 | 0.1296 | 0.3231 | 0.1502 | 0.6916 | 0.1941 | 0.0219 |
| D1 s2 | 0.1341 | 0.1166 | 0.3586 | 0.1416 | 0.6949 | 0.1756 | 0.0270 |
| D2 s2 | 0.1220 | 0.0392 | 0.0000 | 0.1508 | 0.6971 | 0.1471 | 0.0370 |
| D3 s2 | 0.0257 | 0.0078 | 0.9268 | 0.0583 | 0.6927 | 0.1218 | 0.0567 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9997 | - | - | - | - | - |
| D2 s0 | - | 0.0016 | 625.0000 | 0.0115 | 16 | - |
| D3 s0 | - | - | - | 0.0115 | 16 | 0.6474 |
| D1 s1 | 1.0000 | - | - | - | - | - |
| D2 s1 | - | 0.0021 | 468.7500 | 0.0132 | 11 | - |
| D3 s1 | - | - | - | 0.0132 | 11 | 0.6517 |
| D1 s2 | 0.9997 | - | - | - | - | - |
| D2 s2 | - | 0.0023 | 441.1765 | 0.0437 | 10 | - |
| D3 s2 | - | - | - | 0.0437 | 10 | 0.4421 |

## Conditions

Not evaluated: a precondition failed.

