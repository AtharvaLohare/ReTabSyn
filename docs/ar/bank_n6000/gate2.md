# Gate 2: bank_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0699 is not below 0.05
- A/model seed 1: parse-failure rate 0.0710 is not below 0.05
- A/model seed 2: parse-failure rate 0.0730 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/bank_n6000.yaml` (sha256 `ec34a3a4138eb764…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.6696219524858695, B: 0.667562733309932
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0699 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0710 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0730 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0699 | True |  |
| B/model s0 | 10000 | 0.0069 | True |  |
| A/default s0 | 10000 | 0.0083 | True |  |
| B/default s0 | 10000 | 0.0006 | True |  |
| A/model s1 | 10000 | 0.0710 | True |  |
| B/model s1 | 10000 | 0.0191 | True |  |
| A/default s1 | 10000 | 0.0062 | True |  |
| B/default s1 | 10000 | 0.0150 | True |  |
| A/model s2 | 10000 | 0.0730 | True |  |
| B/model s2 | 10000 | 0.0069 | True |  |
| A/default s2 | 10000 | 0.0079 | True |  |
| B/default s2 | 10000 | 0.0028 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0199 | 0.0102 | 0.9135 | 0.0000 | 285 |
| A s0 | 0.0327 | -0.0023 | 1.0216 | 0.0000 | 285 |
| B s0 | 0.1988 | 0.0528 | 0.0150 | 0.6311 | 285 |
| floor s1 | 0.0246 | 0.0075 | 0.9399 | 0.0000 | 244 |
| A s1 | 0.0333 | -0.0032 | 1.0154 | 0.0000 | 244 |
| B s1 | 0.1473 | 0.0824 | 0.1097 | 0.3462 | 240 |
| floor s2 | 0.0224 | 0.0084 | 0.9182 | 0.0000 | 258 |
| A s2 | 0.0317 | -0.0087 | 1.0211 | 0.0000 | 258 |
| B s2 | 0.1347 | 0.0597 | 0.0690 | 0.5057 | 257 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0199 | 0.0102 | 0.9135 | 0.0000 | 285 |
| A s0 | 0.0746 | 0.0558 | 0.5715 | 0.0243 | 285 |
| B s0 | 0.2088 | 0.0630 | 0.0000 | 0.7670 | 282 |
| floor s1 | 0.0246 | 0.0075 | 0.9399 | 0.0000 | 244 |
| A s1 | 0.0746 | 0.0659 | 0.5861 | 0.0076 | 244 |
| B s1 | 0.1805 | 0.1095 | 0.0365 | 0.5504 | 238 |
| floor s2 | 0.0224 | 0.0084 | 0.9182 | 0.0000 | 258 |
| A s2 | 0.0657 | 0.0534 | 0.5999 | 0.0339 | 258 |
| B s2 | 0.1725 | 0.0623 | 0.0019 | 0.6477 | 257 |

## Conditions

Not evaluated: a precondition failed (§9.1).

