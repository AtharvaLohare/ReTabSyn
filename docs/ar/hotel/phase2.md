# Phase 2 go / no-go: hotel

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- B seed 0: parse-failure rate 0.0800 is not below 0.05
- D2 seed 0: 30 rows, expected exactly 10000
- D2 seed 0: parse-failure rate 0.0750 is not below 0.05
- D3 seed 0: parse-failure rate 0.0750 is not below 0.05
- D2 seed 1: 52 rows, expected exactly 10000
- B seed 2: parse-failure rate 0.1140 is not below 0.05
- D2 seed 2: 118 rows, expected exactly 10000
- D2 seed 2: parse-failure rate 0.1155 is not below 0.05
- D3 seed 2: parse-failure rate 0.1155 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/hotel.yaml` (sha256 `98b4371f4959ac80…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - B seed 0: parse-failure rate 0.0800 is not below 0.05
  - D2 seed 0: 30 rows, expected exactly 10000
  - D2 seed 0: parse-failure rate 0.0750 is not below 0.05
  - D3 seed 0: parse-failure rate 0.0750 is not below 0.05
  - D2 seed 1: 52 rows, expected exactly 10000
  - B seed 2: parse-failure rate 0.1140 is not below 0.05
  - D2 seed 2: 118 rows, expected exactly 10000
  - D2 seed 2: parse-failure rate 0.1155 is not below 0.05
  - D3 seed 2: parse-failure rate 0.1155 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0800 | True |  |
| C s0 | 10000 | 0.0177 | True |  |
| D1 s0 | 10000 | 0.0750 | True |  |
| D2 s0 | 30 | 0.0750 | True |  |
| D3 s0 | 10000 | 0.0750 | True |  |
| B s1 | 10000 | 0.0356 | True |  |
| C s1 | 10000 | 0.0195 | True |  |
| D1 s1 | 10000 | 0.0370 | True |  |
| D2 s1 | 52 | 0.0370 | True |  |
| D3 s1 | 10000 | 0.0370 | True |  |
| B s2 | 10000 | 0.1140 | True |  |
| C s2 | 10000 | 0.0184 | True |  |
| D1 s2 | 10000 | 0.1155 | True |  |
| D2 s2 | 118 | 0.1155 | True |  |
| D3 s2 | 10000 | 0.1155 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0264 | 0.0150 | 0.8829 | 0.0351 | - | - | - |
| B s0 | 0.1220 | 0.0386 | 0.2875 | 0.1843 | 0.7549 | 0.0001 | 0.4674 |
| C s0 | 0.1119 | 0.0547 | 0.3411 | 0.1726 | 0.7528 | 0.0000 | 0.5224 |
| D1 s0 | 0.1181 | 0.0375 | 0.3704 | 0.1787 | 0.7376 | 0.0001 | 0.4702 |
| D2 s0 | 0.1223 | 0.0534 | 0.0000 | 0.2058 | 0.6254 | 0.0000 | 1.4147 |
| D3 s0 | 0.0349 | 0.0253 | 0.7933 | 0.1466 | 0.7333 | 0.0000 | 0.6295 |
| floor s1 | 0.0376 | 0.0283 | 0.8808 | 0.0273 | - | - | - |
| B s1 | 0.1883 | 0.0983 | 0.1764 | 0.1156 | 0.7497 | 0.0001 | 0.2119 |
| C s1 | 0.1351 | 0.0673 | 0.2727 | 0.1208 | 0.7594 | 0.0000 | 0.2732 |
| D1 s1 | 0.1893 | 0.1006 | 0.1723 | 0.1169 | 0.7481 | 0.0001 | 0.2186 |
| D2 s1 | 0.1296 | 0.0342 | 0.0000 | 0.1231 | 0.6629 | 0.0000 | 0.3759 |
| D3 s1 | 0.0480 | 0.0375 | 0.8606 | 0.0934 | 0.7534 | 0.0019 | 0.3243 |
| floor s2 | 0.0247 | 0.0143 | 0.9225 | 0.0236 | - | - | - |
| B s2 | 0.0914 | 0.0211 | 0.4395 | 0.1064 | 0.7643 | 0.0002 | 0.4058 |
| C s2 | 0.0641 | 0.0326 | 0.5575 | 0.1228 | 0.7515 | 0.0000 | 0.3600 |
| D1 s2 | 0.0919 | 0.0250 | 0.4146 | 0.1010 | 0.7701 | 0.0000 | 0.4035 |
| D2 s2 | 0.0764 | 0.0239 | 0.7683 | 0.0829 | 0.7305 | 0.0000 | 0.4189 |
| D3 s2 | 0.0366 | 0.0248 | 0.8516 | 0.0906 | 0.7611 | 0.0000 | 0.3562 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9911 | - | - | - | - | - |
| D2 s0 | - | 0.0010 | 1000.0000 | 0.0091 | 33 | - |
| D3 s0 | - | - | - | 0.0091 | 33 | 0.5529 |
| D1 s1 | 0.9990 | - | - | - | - | - |
| D2 s1 | - | 0.0017 | 576.9231 | 0.0270 | 50 | - |
| D3 s1 | - | - | - | 0.0270 | 50 | 0.5027 |
| D1 s2 | 1.0000 | - | - | - | - | - |
| D2 s2 | - | 0.0039 | 254.2373 | 0.0649 | 25 | - |
| D3 s2 | - | - | - | 0.0649 | 25 | 0.3611 |

## Conditions

Not evaluated: a precondition failed.

