# Gate 2: churn_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- utility sanity: B's mean primary utility 0.7177 is more than 0.01 below A's 0.7674

## Inputs

- dataset card: `configs/ar/datasets/churn_n6000.yaml` (sha256 `bdff1e281d0a7a98…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/churn_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/churn_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7674022472489906, B: 0.7176936671955829
- **FAILED**
  - utility sanity: B's mean primary utility 0.7177 is more than 0.01 below A's 0.7674

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0222 | True |  |
| B/model s0 | 10000 | 0.0042 | True |  |
| A/default s0 | 10000 | 0.0010 | True |  |
| B/default s0 | 10000 | 0.0011 | True |  |
| A/model s1 | 10000 | 0.0225 | True |  |
| B/model s1 | 10000 | 0.0072 | True |  |
| A/default s1 | 10000 | 0.0015 | True |  |
| B/default s1 | 10000 | 0.0037 | True |  |
| A/model s2 | 10000 | 0.0230 | True |  |
| B/model s2 | 10000 | 0.0063 | True |  |
| A/default s2 | 10000 | 0.0015 | True |  |
| B/default s2 | 10000 | 0.0008 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0287 | 0.0105 | 1.0472 | 0.0000 | 73 |
| A s0 | 0.0325 | 0.0088 | 1.0715 | 0.0000 | 73 |
| B s0 | 0.1706 | 0.1351 | 0.3202 | 0.3043 | 73 |
| floor s1 | 0.0267 | 0.0184 | 0.9994 | 0.0000 | 29 |
| A s1 | 0.0419 | 0.0105 | 0.9701 | 0.0000 | 29 |
| B s1 | 0.1943 | 0.1066 | 0.3561 | 0.0000 | 29 |
| floor s2 | 0.0291 | 0.0025 | 1.0921 | 0.0000 | 76 |
| A s2 | 0.0308 | -0.0026 | 1.1054 | 0.0000 | 76 |
| B s2 | 0.1976 | 0.1504 | 0.2072 | 0.3571 | 75 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0287 | 0.0105 | 1.0472 | 0.0000 | 73 |
| A s0 | 0.1774 | 0.1726 | 0.5874 | 0.0000 | 73 |
| B s0 | 0.2606 | 0.2594 | 0.0493 | 0.4348 | 73 |
| floor s1 | 0.0267 | 0.0184 | 0.9994 | 0.0000 | 29 |
| A s1 | 0.1906 | 0.1786 | 0.1720 | 0.0000 | 29 |
| B s1 | 0.3043 | 0.1838 | 0.1272 | 0.3333 | 28 |
| floor s2 | 0.0291 | 0.0025 | 1.0921 | 0.0000 | 76 |
| A s2 | 0.1480 | 0.1385 | 0.8468 | 0.0000 | 76 |
| B s2 | 0.2640 | 0.2594 | 0.0090 | 0.5185 | 73 |

## Conditions

Not evaluated: a precondition failed (§9.1).

