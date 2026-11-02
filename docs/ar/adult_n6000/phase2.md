# Phase 2 go / no-go: adult_n6000

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 103 rows, expected exactly 10000
- D2 seed 1: 385 rows, expected exactly 10000
- D2 seed 2: 125 rows, expected exactly 10000
- the lever check escalated (§10.1 step 3): the method was to be adapted with the user before Phase 2 ran

## Inputs

- dataset card: `configs/ar/datasets/adult_n6000.yaml` (sha256 `1f1f0f7af4de7a3d…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 103 rows, expected exactly 10000
  - D2 seed 1: 385 rows, expected exactly 10000
  - D2 seed 2: 125 rows, expected exactly 10000
  - the lever check escalated (§10.1 step 3): the method was to be adapted with the user before Phase 2 ran

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0221 | True |  |
| C s0 | 10000 | 0.0083 | True |  |
| D1 s0 | 10000 | 0.0209 | True |  |
| D2 s0 | 103 | 0.0209 | True |  |
| D3 s0 | 10000 | 0.0209 | True |  |
| B s1 | 10000 | 0.0246 | True |  |
| C s1 | 10000 | 0.0062 | True |  |
| D1 s1 | 10000 | 0.0229 | True |  |
| D2 s1 | 385 | 0.0229 | True |  |
| D3 s1 | 10000 | 0.0229 | True |  |
| B s2 | 10000 | 0.0125 | True |  |
| C s2 | 10000 | 0.0058 | True |  |
| D1 s2 | 10000 | 0.0128 | True |  |
| D2 s2 | 125 | 0.0128 | True |  |
| D3 s2 | 10000 | 0.0128 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0213 | 0.0143 | 0.9218 | 0.0183 | - | - | - |
| B s0 | 0.1156 | 0.0694 | 0.6080 | 0.1447 | 0.8358 | 0.0000 | 0.0782 |
| C s0 | 0.0963 | 0.0858 | 0.5285 | 0.0949 | 0.8308 | 0.0000 | 0.0820 |
| D1 s0 | 0.1174 | 0.0737 | 0.5625 | 0.1425 | 0.8364 | 0.0000 | 0.0785 |
| D2 s0 | 0.1483 | 0.0552 | 0.1761 | 0.1593 | 0.7840 | 0.0000 | 0.1117 |
| D3 s0 | 0.0292 | 0.0172 | 0.8433 | 0.0973 | 0.8227 | 0.0000 | 0.0925 |
| floor s1 | 0.0204 | 0.0143 | 0.9832 | 0.0193 | - | - | - |
| B s1 | 0.0798 | 0.0249 | 0.9131 | 0.0926 | 0.8433 | 0.0000 | 0.0890 |
| C s1 | 0.0608 | 0.0515 | 0.8088 | 0.0727 | 0.8313 | 0.0000 | 0.0969 |
| D1 s1 | 0.0749 | 0.0388 | 0.9609 | 0.0857 | 0.8422 | 0.0001 | 0.0882 |
| D2 s1 | 0.0568 | 0.0167 | 0.8264 | 0.0847 | 0.8096 | 0.0000 | 0.1021 |
| D3 s1 | 0.0271 | 0.0183 | 0.9423 | 0.0627 | 0.8377 | 0.0000 | 0.0918 |
| floor s2 | 0.0198 | 0.0080 | 0.9619 | 0.0229 | - | - | - |
| B s2 | 0.1201 | 0.0282 | 0.3464 | 0.1084 | 0.8413 | 0.0000 | 0.0866 |
| C s2 | 0.0726 | 0.0655 | 0.4691 | 0.0956 | 0.8212 | 0.0000 | 0.0939 |
| D1 s2 | 0.1202 | 0.0265 | 0.4102 | 0.1057 | 0.8419 | 0.0000 | 0.0851 |
| D2 s2 | 0.1107 | 0.0667 | 0.3574 | 0.1727 | 0.7839 | 0.0000 | 0.0887 |
| D3 s2 | 0.0254 | 0.0141 | 0.9257 | 0.1993 | 0.8403 | 0.0000 | 0.1088 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9995 | - | - | - | - | - |
| D2 s0 | - | 0.0034 | 291.2621 | 0.1158 | 12 | - |
| D3 s0 | - | - | - | 0.1158 | 12 | 0.3349 |
| D1 s1 | 0.9997 | - | - | - | - | - |
| D2 s1 | - | 0.0128 | 77.9221 | 0.4520 | 2 | - |
| D3 s1 | - | - | - | 0.4520 | 2 | 0.2120 |
| D1 s2 | 0.9997 | - | - | - | - | - |
| D2 s2 | - | 0.0042 | 240.0000 | 0.0807 | 24 | - |
| D3 s2 | - | - | - | 0.0807 | 24 | 0.3625 |

## Conditions

Not evaluated: a precondition failed.

