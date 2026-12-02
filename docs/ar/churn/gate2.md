# Gate 2: churn

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- B/model seed 0: parse-failure rate 0.0641 is not below 0.05
- B/model seed 2: parse-failure rate 0.1051 is not below 0.05
- B/default seed 2: parse-failure rate 0.0632 is not below 0.05
- utility sanity: B's mean primary utility 0.7186 is more than 0.01 below A's 0.7618

## Inputs

- dataset card: `configs/ar/datasets/churn.yaml` (sha256 `fc4f7df71addfe29…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.761781200682861, B: 0.7186011240545085
- **FAILED**
  - B/model seed 0: parse-failure rate 0.0641 is not below 0.05
  - B/model seed 2: parse-failure rate 0.1051 is not below 0.05
  - B/default seed 2: parse-failure rate 0.0632 is not below 0.05
  - utility sanity: B's mean primary utility 0.7186 is more than 0.01 below A's 0.7618

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0206 | True |  |
| B/model s0 | 10000 | 0.0641 | True |  |
| A/default s0 | 10000 | 0.0019 | True |  |
| B/default s0 | 10000 | 0.0273 | True |  |
| A/model s1 | 10000 | 0.0281 | True |  |
| B/model s1 | 10000 | 0.0454 | True |  |
| A/default s1 | 10000 | 0.0020 | True |  |
| B/default s1 | 10000 | 0.0117 | True |  |
| A/model s2 | 10000 | 0.0256 | True |  |
| B/model s2 | 10000 | 0.1051 | True |  |
| A/default s2 | 10000 | 0.0021 | True |  |
| B/default s2 | 10000 | 0.0632 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0325 | -0.0069 | 1.0148 | 0.0000 | 19 |
| A s0 | 0.0270 | -0.0128 | 1.0329 | 0.0000 | 19 |
| B s0 | 0.1377 | 0.1369 | 0.0306 | 0.5833 | 19 |
| floor s1 | 0.0513 | 0.0471 | 0.8201 | 0.0000 | 18 |
| A s1 | 0.0579 | 0.0545 | 0.7250 | 0.0000 | 18 |
| B s1 | 0.2587 | 0.2522 | 0.0045 | 0.9091 | 18 |
| floor s2 | 0.0337 | 0.0070 | 1.0432 | 0.0000 | 19 |
| A s2 | 0.0301 | -0.0161 | 1.1316 | 0.0000 | 19 |
| B s2 | 0.2516 | 0.2516 | 0.0145 | 0.6250 | 19 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0325 | -0.0069 | 1.0148 | 0.0000 | 19 |
| A s0 | 0.1143 | 0.0981 | 0.9388 | 0.0000 | 19 |
| B s0 | 0.1938 | 0.1827 | 0.0082 | 0.7500 | 19 |
| floor s1 | 0.0513 | 0.0471 | 0.8201 | 0.0000 | 18 |
| A s1 | 0.1046 | 0.1035 | 0.5755 | 0.0000 | 18 |
| B s1 | 0.2661 | 0.2509 | 0.0000 | 0.9091 | 18 |
| floor s2 | 0.0337 | 0.0070 | 1.0432 | 0.0000 | 19 |
| A s2 | 0.1282 | 0.1232 | 0.9090 | 0.0000 | 19 |
| B s2 | 0.3035 | 0.3035 | 0.0000 | 0.8750 | 19 |

## Conditions

Not evaluated: a precondition failed (§9.1).

