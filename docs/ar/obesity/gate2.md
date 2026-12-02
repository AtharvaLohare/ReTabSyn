# Gate 2: obesity

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0870 is not below 0.05
- B/model seed 0: parse-failure rate 0.1534 is not below 0.05
- B/default seed 0: parse-failure rate 0.0593 is not below 0.05
- A/model seed 1: parse-failure rate 0.0726 is not below 0.05
- B/model seed 1: parse-failure rate 0.2039 is not below 0.05
- B/default seed 1: parse-failure rate 0.1151 is not below 0.05
- A/model seed 2: parse-failure rate 0.0701 is not below 0.05
- B/model seed 2: parse-failure rate 0.1904 is not below 0.05
- B/default seed 2: parse-failure rate 0.1161 is not below 0.05
- utility sanity: B's mean primary utility 0.7902 is more than 0.01 below A's 0.9282

## Inputs

- dataset card: `configs/ar/datasets/obesity.yaml` (sha256 `615afa0343186cc2…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/obesity/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/obesity/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/obesity/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/obesity/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.9282194895610002, B: 0.7902339166100245
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0870 is not below 0.05
  - B/model seed 0: parse-failure rate 0.1534 is not below 0.05
  - B/default seed 0: parse-failure rate 0.0593 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0726 is not below 0.05
  - B/model seed 1: parse-failure rate 0.2039 is not below 0.05
  - B/default seed 1: parse-failure rate 0.1151 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0701 is not below 0.05
  - B/model seed 2: parse-failure rate 0.1904 is not below 0.05
  - B/default seed 2: parse-failure rate 0.1161 is not below 0.05
  - utility sanity: B's mean primary utility 0.7902 is more than 0.01 below A's 0.9282

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0870 | True |  |
| B/model s0 | 10000 | 0.1534 | True |  |
| A/default s0 | 10000 | 0.0229 | True |  |
| B/default s0 | 10000 | 0.0593 | True |  |
| A/model s1 | 10000 | 0.0726 | True |  |
| B/model s1 | 10000 | 0.2039 | True |  |
| A/default s1 | 10000 | 0.0182 | True |  |
| B/default s1 | 10000 | 0.1151 | True |  |
| A/model s2 | 10000 | 0.0701 | True |  |
| B/model s2 | 10000 | 0.1904 | True |  |
| A/default s2 | 10000 | 0.0115 | True |  |
| B/default s2 | 10000 | 0.1161 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0722 | 0.0407 | 0.9697 | 0.0000 | 264 |
| A s0 | 0.1012 | -0.0600 | 1.4863 | 0.0000 | 264 |
| B s0 | 0.1750 | -0.0579 | 1.0286 | 0.0632 | 264 |
| floor s1 | 0.0616 | 0.0416 | 0.8687 | 0.0000 | 268 |
| A s1 | 0.0970 | -0.0677 | 1.5099 | 0.0000 | 268 |
| B s1 | 0.1771 | -0.0419 | 0.3916 | 0.2105 | 267 |
| floor s2 | 0.0684 | 0.0302 | 0.9277 | 0.0000 | 431 |
| A s2 | 0.0925 | -0.0514 | 1.4937 | 0.0000 | 431 |
| B s2 | 0.2017 | -0.0987 | 1.4530 | 0.0307 | 429 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0722 | 0.0407 | 0.9697 | 0.0000 | 264 |
| A s0 | 0.1046 | -0.0072 | 1.1075 | 0.0421 | 264 |
| B s0 | 0.2112 | -0.0490 | 0.6978 | 0.1474 | 264 |
| floor s1 | 0.0616 | 0.0416 | 0.8687 | 0.0000 | 268 |
| A s1 | 0.1113 | -0.0373 | 1.2408 | 0.0261 | 268 |
| B s1 | 0.1805 | -0.0156 | 0.2381 | 0.3717 | 266 |
| floor s2 | 0.0684 | 0.0302 | 0.9277 | 0.0000 | 431 |
| A s2 | 0.1193 | 0.0016 | 1.1882 | 0.0122 | 431 |
| B s2 | 0.2269 | -0.1076 | 1.1501 | 0.0920 | 429 |

## Conditions

Not evaluated: a precondition failed (§9.1).

