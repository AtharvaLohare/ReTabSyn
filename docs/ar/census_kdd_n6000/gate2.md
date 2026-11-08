# Gate 2: census_kdd_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 1: parse-failure rate 0.0508 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/census_kdd_n6000.yaml` (sha256 `8265474062f50053…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7676880020481928, B: 0.7897740947549431
- **FAILED**
  - A/model seed 1: parse-failure rate 0.0508 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0499 | True |  |
| B/model s0 | 10000 | 0.0080 | True |  |
| A/default s0 | 10000 | 0.0091 | True |  |
| B/default s0 | 10000 | 0.0009 | True |  |
| A/model s1 | 10000 | 0.0508 | True |  |
| B/model s1 | 10000 | 0.0022 | True |  |
| A/default s1 | 10000 | 0.0105 | True |  |
| B/default s1 | 10000 | 0.0001 | True |  |
| A/model s2 | 10000 | 0.0478 | True |  |
| B/model s2 | 10000 | 0.0026 | True |  |
| A/default s2 | 10000 | 0.0056 | True |  |
| B/default s2 | 10000 | 0.0005 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0167 | 0.0042 | 0.9728 | 0.0000 | 241 |
| A s0 | 0.0286 | 0.0165 | 0.9117 | 0.0000 | 241 |
| B s0 | 0.1110 | 0.0798 | 0.3552 | 0.2932 | 241 |
| floor s1 | 0.0167 | 0.0066 | 0.9685 | 0.0000 | 476 |
| A s1 | 0.0352 | 0.0240 | 0.8773 | 0.0000 | 476 |
| B s1 | 0.1061 | 0.0297 | 0.7479 | 0.1720 | 476 |
| floor s2 | 0.0131 | 0.0034 | 0.9829 | 0.0000 | 473 |
| A s2 | 0.0345 | 0.0249 | 0.9014 | 0.0000 | 473 |
| B s2 | 0.1029 | 0.0617 | 0.4501 | 0.2449 | 471 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0167 | 0.0042 | 0.9728 | 0.0000 | 241 |
| A s0 | 0.1015 | 0.0967 | 0.4211 | 0.0451 | 241 |
| B s0 | 0.1449 | 0.1149 | 0.2370 | 0.3561 | 240 |
| floor s1 | 0.0167 | 0.0066 | 0.9685 | 0.0000 | 476 |
| A s1 | 0.1176 | 0.1122 | 0.3372 | 0.0541 | 476 |
| B s1 | 0.1509 | 0.1060 | 0.2616 | 0.2484 | 476 |
| floor s2 | 0.0131 | 0.0034 | 0.9829 | 0.0000 | 473 |
| A s2 | 0.1193 | 0.1168 | 0.3110 | 0.0746 | 473 |
| B s2 | 0.1480 | 0.1235 | 0.1018 | 0.3889 | 461 |

## Conditions

Not evaluated: a precondition failed (§9.1).

