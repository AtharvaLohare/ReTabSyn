# Phase 2 go / no-go: census_kdd

**Verdict: STOP: precondition failed**

Protocol §11, applied mechanically to **target rules, model setting** (S62). The
thresholds were fixed before any result and are the same for every dataset (§13 G9).
The operational readings marked † in §11 are the ones the user confirmed on
2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in
every seed, as §11 writes; the other conditions carry no seed quantifier and are read
on the mean over seeds, with the per-seed values reported next to them.

## Verdict reasons

- D2 seed 0: 174 rows, expected exactly 10000
- D2 seed 1: 180 rows, expected exactly 10000
- D2 seed 2: 168 rows, expected exactly 10000

## Inputs

- dataset card: `configs/ar/datasets/census_kdd.yaml` (sha256 `78541223c23bf14e…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,
  not read from a score file.

- `B_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s0/samples/B_model`
- `B_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s1/samples/B_model`
- `B_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s2/samples/B_model`
- `C_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s0/C/samples/model`
- `C_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s1/C/samples/model`
- `C_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s2/C/samples/model`
- `D1_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s0/D1`
- `D1_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s1/D1`
- `D1_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s2/D1`
- `D2_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s0/D2`
- `D2_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s1/D2`
- `D2_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s2/D2`
- `D3_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s0/D3`
- `D3_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s1/D3`
- `D3_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s2/D3`
- `lever_check`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/phase2/lever_check.json`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s2`

## Preconditions

- tables verified: 12 of 12 (B, C, D2, D3), each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55); the D
  tables inherit the pool's rate, because their rows are the pool's rows
- **FAILED**
  - D2 seed 0: 174 rows, expected exactly 10000
  - D2 seed 1: 180 rows, expected exactly 10000
  - D2 seed 2: 168 rows, expected exactly 10000

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| B s0 | 10000 | 0.0131 | True |  |
| C s0 | 10000 | 0.0114 | True |  |
| D1 s0 | 10000 | 0.0109 | True |  |
| D2 s0 | 174 | 0.0109 | True |  |
| D3 s0 | 10000 | 0.0109 | True |  |
| B s1 | 10000 | 0.0194 | True |  |
| C s1 | 10000 | 0.0031 | True |  |
| D1 s1 | 10000 | 0.0205 | True |  |
| D2 s1 | 180 | 0.0205 | True |  |
| D3 s1 | 10000 | 0.0205 | True |  |
| B s2 | 10000 | 0.0117 | True |  |
| C s2 | 10000 | 0.0046 | True |  |
| D1 s2 | 10000 | 0.0127 | True |  |
| D2 s2 | 168 | 0.0127 | True |  |
| D3 s2 | 10000 | 0.0127 | True |  |

## Metrics (target rules, model setting)

| table | wMAE | exaggeration | retention | heldout wMAE | primary utility | exact copies | median DCR |
|---|---|---|---|---|---|---|---|
| floor s0 | 0.0356 | 0.0195 | 0.8954 | 0.0293 | - | - | - |
| B s0 | 0.1293 | 0.1217 | 0.2341 | 0.0878 | 0.7653 | 0.0327 | 1.4142 |
| C s0 | 0.0816 | 0.0747 | 0.5237 | 0.0776 | 0.7660 | 0.0282 | 1.4148 |
| D1 s0 | 0.1306 | 0.1205 | 0.2604 | 0.0892 | 0.7721 | 0.0321 | 1.4142 |
| D2 s0 | 0.0932 | 0.0271 | 0.9169 | 0.1078 | 0.7101 | 0.0460 | 1.4151 |
| D3 s0 | 0.0371 | 0.0202 | 0.8800 | 0.0789 | 0.7470 | 0.0293 | 1.4154 |
| floor s1 | 0.0374 | 0.0337 | 0.7742 | 0.0353 | - | - | - |
| B s1 | 0.1106 | 0.0341 | 0.3897 | 0.1238 | 0.7564 | 0.0356 | 1.4142 |
| C s1 | 0.0801 | 0.0495 | 0.5469 | 0.0946 | 0.7630 | 0.0262 | 1.4145 |
| D1 s1 | 0.1146 | 0.0450 | 0.3641 | 0.1282 | 0.7585 | 0.0367 | 1.4142 |
| D2 s1 | 0.0826 | 0.0397 | 0.5435 | 0.0892 | 0.7099 | 0.0278 | 1.4153 |
| D3 s1 | 0.0407 | 0.0364 | 0.7311 | 0.0850 | 0.7630 | 0.0296 | 1.4145 |
| floor s2 | 0.0320 | 0.0255 | 0.8597 | 0.0327 | - | - | - |
| B s2 | 0.0940 | 0.0561 | 0.3224 | 0.1153 | 0.7713 | 0.0422 | 1.4142 |
| C s2 | 0.0814 | 0.0741 | 0.4127 | 0.0986 | 0.7739 | 0.0357 | 1.4143 |
| D1 s2 | 0.0929 | 0.0598 | 0.3180 | 0.1083 | 0.7730 | 0.0427 | 1.4142 |
| D2 s2 | 0.0868 | 0.0496 | 0.5223 | 0.1091 | 0.7149 | 0.0298 | 1.4145 |
| D3 s2 | 0.0340 | 0.0259 | 0.8473 | 0.0770 | 0.7716 | 0.0219 | 1.4153 |

## Efficiency (§7.5)

| table | keep_rate | acceptance | rows_per_kept_row | ess_fraction | rules_stuck | duplicate_share |
|---|---|---|---|---|---|---|
| D1 s0 | 0.9850 | - | - | - | - | - |
| D2 s0 | - | 0.0058 | 172.4138 | 0.1350 | 6 | - |
| D3 s0 | - | - | - | 0.1350 | 6 | 0.3455 |
| D1 s1 | 0.9969 | - | - | - | - | - |
| D2 s1 | - | 0.0060 | 166.6667 | 0.1173 | 6 | - |
| D3 s1 | - | - | - | 0.1173 | 6 | 0.3567 |
| D1 s2 | 0.9497 | - | - | - | - | - |
| D2 s2 | - | 0.0056 | 178.5714 | 0.0499 | 4 | - |
| D3 s2 | - | - | - | 0.0499 | 4 | 0.4618 |

## Conditions

Not evaluated: a precondition failed.

