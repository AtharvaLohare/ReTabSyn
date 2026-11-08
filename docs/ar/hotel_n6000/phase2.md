# Phase 2 go / no-go: hotel_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 26 rows, expected exactly 10000
- D2 seed 1: 69 rows, expected exactly 10000
- D2 seed 2: 77 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/hotel_n6000.yaml` (sha256 `5d500578ddee7c50…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 26 rows, expected exactly 10000
  - D2 seed 1: 69 rows, expected exactly 10000
  - D2 seed 2: 77 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0068 | True |  |
| C s0 | 10000 | 0.0035 | True |  |
| D1 s0 | 10000 | 0.0058 | True |  |
| D2 s0 | 26 | 0.0058 | True |  |
| D3 s0 | 10000 | 0.0058 | True |  |
| B s1 | 10000 | 0.0152 | True |  |
| C s1 | 10000 | 0.0051 | True |  |
| D1 s1 | 10000 | 0.0157 | True |  |
| D2 s1 | 69 | 0.0157 | True |  |
| D3 s1 | 10000 | 0.0157 | True |  |
| B s2 | 10000 | 0.0051 | True |  |
| C s2 | 10000 | 0.0042 | True |  |
| D1 s2 | 10000 | 0.0056 | True |  |
| D2 s2 | 77 | 0.0056 | True |  |
| D3 s2 | 10000 | 0.0056 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0126 | 0.0030 | 0.9753 | 0.0165 | - | - | - |
| B s0 | 0.1041 | 0.0380 | 0.2307 | 0.1911 | 0.7905 | 0.0001 | 0.1139 |
| C s0 | 0.0928 | 0.0342 | 0.5490 | 0.1843 | 0.7646 | 0.0002 | 0.1097 |
| D1 s0 | 0.1080 | 0.0396 | 0.3342 | 0.1917 | 0.7858 | 0.0001 | 0.1162 |
| D2 s0 | 0.2013 | -0.0222 | 0.0000 | 0.2262 | 0.5534 | 0.0000 | 0.1113 |
| D3 s0 | 0.0540 | 0.0290 | 0.8154 | 0.1559 | 0.7735 | 0.0004 | 0.1697 |
| floor s1 | 0.0147 | 0.0067 | 0.9591 | 0.0147 | - | - | - |
| B s1 | 0.1792 | 0.1036 | 0.1344 | 0.1169 | 0.7746 | 0.0001 | 0.1250 |
| C s1 | 0.2085 | 0.1537 | 0.1600 | 0.1289 | 0.7877 | 0.0000 | 0.1150 |
| D1 s1 | 0.1803 | 0.1019 | 0.2317 | 0.1192 | 0.7823 | 0.0000 | 0.1268 |
| D2 s1 | 0.1138 | 0.0608 | 0.0000 | 0.1800 | 0.6840 | 0.0000 | 0.1837 |
| D3 s1 | 0.0444 | 0.0360 | 0.8086 | 0.1359 | 0.7345 | 0.0000 | 0.1634 |
| floor s2 | 0.0142 | 0.0061 | 0.9727 | 0.0143 | - | - | - |
| B s2 | 0.1160 | 0.0167 | 0.6104 | 0.1443 | 0.7712 | 0.0001 | 0.1011 |
| C s2 | 0.0991 | 0.0480 | 0.5572 | 0.1571 | 0.7741 | 0.0001 | 0.0911 |
| D1 s2 | 0.1176 | 0.0230 | 0.6153 | 0.1397 | 0.7616 | 0.0000 | 0.1029 |
| D2 s2 | 0.1235 | 0.0097 | 0.6080 | 0.1242 | 0.6952 | 0.0000 | 0.0945 |
| D3 s2 | 0.0276 | 0.0111 | 0.9475 | 0.0990 | 0.7806 | 0.0000 | 0.1157 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9997 | - | - | - | - | - |
| D2 s0 | - | 0.0009 | 1153.8462 | 0.0091 | 105 | - |
| D3 s0 | - | - | - | 0.0091 | 105 | 0.5810 |
| D1 s1 | 1.0000 | - | - | - | - | - |
| D2 s1 | - | 0.0023 | 434.7826 | 0.0089 | 62 | - |
| D3 s1 | - | - | - | 0.0089 | 62 | 0.8555 |
| D1 s2 | 0.9999 | - | - | - | - | - |
| D2 s2 | - | 0.0026 | 389.6104 | 0.0245 | 54 | - |
| D3 s2 | - | - | - | 0.0245 | 54 | 0.6526 |

## Conditions

Not evaluated: a precondition failed.

