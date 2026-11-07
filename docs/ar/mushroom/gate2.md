# Gate 2: mushroom

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0572 is not below 0.05
- B/model seed 0: parse-failure rate 0.0967 is not below 0.05
- A/model seed 1: parse-failure rate 0.0546 is not below 0.05
- A/model seed 2: parse-failure rate 0.0511 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/mushroom.yaml` (sha256 `6f64f867e12b04f7…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/mushroom/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/mushroom/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.9819831640944584, B: 0.9754147709249601
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0572 is not below 0.05
  - B/model seed 0: parse-failure rate 0.0967 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0546 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0511 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0572 | True |  |
| B/model s0 | 10000 | 0.0967 | True |  |
| A/default s0 | 10000 | 0.0098 | True |  |
| B/default s0 | 10000 | 0.0287 | True |  |
| A/model s1 | 10000 | 0.0546 | True |  |
| B/model s1 | 10000 | 0.0200 | True |  |
| A/default s1 | 10000 | 0.0113 | True |  |
| B/default s1 | 10000 | 0.0042 | True |  |
| A/model s2 | 10000 | 0.0511 | True |  |
| B/model s2 | 10000 | 0.0239 | True |  |
| A/default s2 | 10000 | 0.0071 | True |  |
| B/default s2 | 10000 | 0.0047 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0321 | 0.0105 | 0.9722 | 0.0000 | 952 |
| A s0 | 0.0458 | 0.0157 | 0.9288 | 0.0000 | 952 |
| B s0 | 0.2544 | -0.0847 | 0.5169 | 0.2966 | 910 |
| floor s1 | 0.0376 | 0.0214 | 0.8712 | 0.0000 | 861 |
| A s1 | 0.0527 | 0.0185 | 0.8819 | 0.0000 | 861 |
| B s1 | 0.2348 | -0.0535 | 0.4475 | 0.2452 | 853 |
| floor s2 | 0.0309 | 0.0162 | 0.9166 | 0.0000 | 988 |
| A s2 | 0.0489 | 0.0231 | 0.8666 | 0.0031 | 988 |
| B s2 | 0.1498 | -0.0173 | 0.7431 | 0.2016 | 983 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0321 | 0.0105 | 0.9722 | 0.0000 | 952 |
| A s0 | 0.0676 | 0.0437 | 0.5906 | 0.0304 | 952 |
| B s0 | 0.2710 | -0.0826 | 0.1155 | 0.4895 | 850 |
| floor s1 | 0.0376 | 0.0214 | 0.8712 | 0.0000 | 861 |
| A s1 | 0.0804 | 0.0467 | 0.5129 | 0.0249 | 861 |
| B s1 | 0.2514 | -0.0428 | 0.2054 | 0.3953 | 783 |
| floor s2 | 0.0309 | 0.0162 | 0.9166 | 0.0000 | 988 |
| A s2 | 0.0778 | 0.0532 | 0.5350 | 0.0434 | 988 |
| B s2 | 0.1584 | 0.0063 | 0.5054 | 0.3046 | 973 |

## Conditions

Not evaluated: a precondition failed (§9.1).

