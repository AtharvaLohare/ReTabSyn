# Phase 2 go / no-go: bank

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 62 rows, expected exactly 10000
- D2 seed 1: 164 rows, expected exactly 10000
- D2 seed 2: 233 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/bank.yaml` (sha256 `5f97067c489a43c5…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 62 rows, expected exactly 10000
  - D2 seed 1: 164 rows, expected exactly 10000
  - D2 seed 2: 233 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0204 | True |  |
| C s0 | 10000 | 0.0134 | True |  |
| D1 s0 | 10000 | 0.0201 | True |  |
| D2 s0 | 62 | 0.0201 | True |  |
| D3 s0 | 10000 | 0.0201 | True |  |
| B s1 | 10000 | 0.0122 | True |  |
| C s1 | 10000 | 0.0073 | True |  |
| D1 s1 | 10000 | 0.0123 | True |  |
| D2 s1 | 164 | 0.0123 | True |  |
| D3 s1 | 10000 | 0.0123 | True |  |
| B s2 | 10000 | 0.0383 | True |  |
| C s2 | 10000 | 0.0110 | True |  |
| D1 s2 | 10000 | 0.0345 | True |  |
| D2 s2 | 233 | 0.0345 | True |  |
| D3 s2 | 10000 | 0.0345 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0392 | 0.0123 | 1.0201 | 0.0679 | - | - | - |
| B s0 | 0.1699 | 0.1560 | 0.1390 | 0.0955 | 0.6662 | 0.0000 | 0.2506 |
| C s0 | 0.1187 | 0.1046 | 0.2968 | 0.0918 | 0.6753 | 0.0001 | 0.3163 |
| D1 s0 | 0.1694 | 0.1539 | 0.1732 | 0.1013 | 0.6606 | 0.0000 | 0.2531 |
| D2 s0 | 0.1149 | 0.0017 | 0.6186 | 0.1594 | 0.5809 | 0.0000 | 0.4060 |
| D3 s0 | 0.0485 | 0.0233 | 0.9646 | 0.0956 | 0.6723 | 0.0000 | 0.4214 |
| floor s1 | 0.0633 | 0.0279 | 0.7027 | 0.0645 | - | - | - |
| B s1 | 0.1350 | 0.0922 | 0.3875 | 0.2421 | 0.6840 | 0.0000 | 0.2658 |
| C s1 | 0.0789 | 0.0625 | 0.5265 | 0.2420 | 0.6697 | 0.0000 | 0.3534 |
| D1 s1 | 0.1277 | 0.0926 | 0.4688 | 0.2426 | 0.6824 | 0.0000 | 0.2752 |
| D2 s1 | 0.1249 | 0.0467 | 0.2127 | 0.2571 | 0.6239 | 0.0000 | 0.3131 |
| D3 s1 | 0.0677 | 0.0307 | 0.6436 | 0.2362 | 0.6716 | 0.0000 | 0.3344 |
| floor s2 | 0.0388 | 0.0262 | 0.8019 | 0.0430 | - | - | - |
| B s2 | 0.1274 | 0.0843 | 0.1801 | 0.1838 | 0.6923 | 0.0001 | 0.2358 |
| C s2 | 0.0840 | 0.0691 | 0.3944 | 0.1780 | 0.6836 | 0.0000 | 0.2784 |
| D1 s2 | 0.1241 | 0.0897 | 0.1540 | 0.1961 | 0.6841 | 0.0000 | 0.2260 |
| D2 s2 | 0.0806 | 0.0247 | 0.9328 | 0.2124 | 0.6689 | 0.0000 | 0.3155 |
| D3 s2 | 0.0387 | 0.0241 | 0.8373 | 0.1727 | 0.6888 | 0.0000 | 0.2985 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9957 | - | - | - | - | - |
| D2 s0 | - | 0.0021 | 483.8710 | 0.0407 | 3 | - |
| D3 s0 | - | - | - | 0.0407 | 3 | 0.3622 |
| D1 s1 | 0.9931 | - | - | - | - | - |
| D2 s1 | - | 0.0055 | 182.9268 | 0.1753 | 2 | - |
| D3 s1 | - | - | - | 0.1753 | 2 | 0.2518 |
| D1 s2 | 0.9785 | - | - | - | - | - |
| D2 s2 | - | 0.0078 | 128.7554 | 0.1483 | 1 | - |
| D3 s2 | - | - | - | 0.1483 | 1 | 0.2764 |

## Conditions

Not evaluated: a precondition failed.

