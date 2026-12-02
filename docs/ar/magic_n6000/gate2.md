# Gate 2: magic_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- utility sanity: B's mean primary utility 0.7977 is more than 0.01 below A's 0.8158

## Inputs

- dataset card: `configs/ar/datasets/magic_n6000.yaml` (sha256 `4783a667c8e5f2cc…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.8158475673608422, B: 0.7977059371908203
- **FAILED**
  - utility sanity: B's mean primary utility 0.7977 is more than 0.01 below A's 0.8158

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0212 | True |  |
| B/model s0 | 10000 | 0.0404 | True |  |
| A/default s0 | 10000 | 0.0029 | True |  |
| B/default s0 | 10000 | 0.0172 | True |  |
| A/model s1 | 10000 | 0.0237 | True |  |
| B/model s1 | 10000 | 0.0278 | True |  |
| A/default s1 | 10000 | 0.0031 | True |  |
| B/default s1 | 10000 | 0.0060 | True |  |
| A/model s2 | 10000 | 0.0233 | True |  |
| B/model s2 | 10000 | 0.0225 | True |  |
| A/default s2 | 10000 | 0.0043 | True |  |
| B/default s2 | 10000 | 0.0092 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0270 | -0.0020 | 1.0371 | 0.0000 | 637 |
| A s0 | 0.0425 | -0.0247 | 1.1083 | 0.0000 | 637 |
| B s0 | 0.0848 | 0.0465 | 0.7247 | 0.0159 | 637 |
| floor s1 | 0.0270 | 0.0121 | 0.9652 | 0.0000 | 461 |
| A s1 | 0.0440 | -0.0131 | 1.1159 | 0.0000 | 461 |
| B s1 | 0.0854 | 0.0526 | 0.9497 | 0.0000 | 461 |
| floor s2 | 0.0247 | 0.0052 | 1.0094 | 0.0000 | 546 |
| A s2 | 0.0381 | -0.0150 | 1.1030 | 0.0000 | 546 |
| B s2 | 0.0717 | 0.0165 | 1.0070 | 0.0000 | 546 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0270 | -0.0020 | 1.0371 | 0.0000 | 637 |
| A s0 | 0.0933 | 0.0325 | 0.8909 | 0.0040 | 637 |
| B s0 | 0.1196 | 0.0708 | 0.6120 | 0.0279 | 637 |
| floor s1 | 0.0270 | 0.0121 | 0.9652 | 0.0000 | 461 |
| A s1 | 0.1093 | 0.0873 | 0.8639 | 0.0000 | 461 |
| B s1 | 0.1326 | 0.0966 | 0.8505 | 0.0134 | 461 |
| floor s2 | 0.0247 | 0.0052 | 1.0094 | 0.0000 | 546 |
| A s2 | 0.0866 | 0.0210 | 0.8506 | 0.0000 | 546 |
| B s2 | 0.1005 | 0.0227 | 0.9519 | 0.0052 | 546 |

## Conditions

Not evaluated: a precondition failed (§9.1).

