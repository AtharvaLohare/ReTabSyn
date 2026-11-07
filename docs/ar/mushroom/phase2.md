# Phase 2 go / no-go: mushroom

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- B seed 0: parse-failure rate 0.0967 is not below 0.05
- D2 seed 0: 27 rows, expected exactly 10000
- D2 seed 0: parse-failure rate 0.0953 is not below 0.05
- D3 seed 0: parse-failure rate 0.0953 is not below 0.05
- D2 seed 1: 21 rows, expected exactly 10000
- D2 seed 2: 25 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/mushroom.yaml` (sha256 `6f64f867e12b04f7…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - B seed 0: parse-failure rate 0.0967 is not below 0.05
  - D2 seed 0: 27 rows, expected exactly 10000
  - D2 seed 0: parse-failure rate 0.0953 is not below 0.05
  - D3 seed 0: parse-failure rate 0.0953 is not below 0.05
  - D2 seed 1: 21 rows, expected exactly 10000
  - D2 seed 2: 25 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0967 | True |  |
| C s0 | 10000 | 0.0356 | True |  |
| D1 s0 | 10000 | 0.0953 | True |  |
| D2 s0 | 27 | 0.0953 | True |  |
| D3 s0 | 10000 | 0.0953 | True |  |
| B s1 | 10000 | 0.0200 | True |  |
| C s1 | 10000 | 0.0096 | True |  |
| D1 s1 | 10000 | 0.0199 | True |  |
| D2 s1 | 21 | 0.0199 | True |  |
| D3 s1 | 10000 | 0.0199 | True |  |
| B s2 | 10000 | 0.0239 | True |  |
| C s2 | 10000 | 0.0195 | True |  |
| D1 s2 | 10000 | 0.0247 | True |  |
| D2 s2 | 25 | 0.0247 | True |  |
| D3 s2 | 10000 | 0.0247 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0321 | 0.0105 | 0.9722 | 0.0356 | - | - | - |
| B s0 | 0.2544 | -0.0847 | 0.5169 | 0.2259 | 0.9793 | 0.0675 | 2.0000 |
| C s0 | 0.2536 | -0.0898 | 0.8316 | 0.2882 | 0.9558 | 0.0488 | 2.0000 |
| D1 s0 | 0.2603 | -0.0585 | 0.1455 | 0.2260 | 0.9747 | 0.1497 | 1.4142 |
| D2 s0 | 0.1518 | 0.0111 | 0.0000 | 0.1909 | 0.9555 | 0.1481 | 1.4142 |
| D3 s0 | 0.1004 | -0.0077 | 0.8956 | 0.1165 | 0.9867 | 0.1580 | 1.4142 |
| floor s1 | 0.0376 | 0.0214 | 0.8712 | 0.0337 | - | - | - |
| B s1 | 0.2348 | -0.0535 | 0.4475 | 0.2552 | 0.9618 | 0.0915 | 1.4142 |
| C s1 | 0.2896 | -0.0769 | 0.6588 | 0.3287 | 0.9755 | 0.0919 | 1.4142 |
| D1 s1 | 0.2446 | -0.0392 | 0.1992 | 0.2731 | 0.9755 | 0.1265 | 1.4142 |
| D2 s1 | 0.1713 | 0.0091 | 0.0000 | 0.1693 | 0.9371 | 0.1905 | 1.4142 |
| D3 s1 | 0.0999 | 0.0221 | 0.7581 | 0.1091 | 0.9643 | 0.1793 | 1.4142 |
| floor s2 | 0.0309 | 0.0162 | 0.9166 | 0.0330 | - | - | - |
| B s2 | 0.1498 | -0.0173 | 0.7431 | 0.2072 | 0.9851 | 0.0880 | 1.4142 |
| C s2 | 0.1275 | -0.0373 | 1.0700 | 0.1955 | 0.9939 | 0.0856 | 1.4142 |
| D1 s2 | 0.1567 | 0.0479 | 0.2014 | 0.2213 | 0.9793 | 0.1334 | 1.4142 |
| D2 s2 | 0.1365 | 0.0558 | 0.0000 | 0.1761 | 0.9594 | 0.3600 | 1.4142 |
| D3 s2 | 0.0646 | 0.0178 | 0.9422 | 0.0936 | 0.9917 | 0.2172 | 1.4142 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.4469 | - | - | - | - | - |
| D2 s0 | - | 0.0009 | 1111.1111 | 0.0024 | 129 | - |
| D3 s0 | - | - | - | 0.0024 | 129 | 0.9534 |
| D1 s1 | 0.7406 | - | - | - | - | - |
| D2 s1 | - | 0.0007 | 1428.5714 | 0.0021 | 76 | - |
| D3 s1 | - | - | - | 0.0021 | 76 | 0.9533 |
| D1 s2 | 0.6085 | - | - | - | - | - |
| D2 s2 | - | 0.0008 | 1200.0000 | 0.0034 | 49 | - |
| D3 s2 | - | - | - | 0.0034 | 49 | 0.9446 |

## Conditions

Not evaluated: a precondition failed.

