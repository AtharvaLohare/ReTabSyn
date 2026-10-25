# Gate 2: adult

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- B/model seed 0: parse-failure rate 0.8005 is not below 0.05
- B/default seed 0: parse-failure rate 0.6343 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/adult.yaml` (sha256 `3b348862e661b136…`)
- seeds: [0]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s0`

## Preconditions (§9.1)

- tables verified: 4 of 4, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.799325281206691, B: 0.8157878353262213
- **FAILED**
  - B/model seed 0: parse-failure rate 0.8005 is not below 0.05
  - B/default seed 0: parse-failure rate 0.6343 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0439 | True |  |
| B/model s0 | 10000 | 0.8005 | True |  |
| A/default s0 | 10000 | 0.0054 | True |  |
| B/default s0 | 10000 | 0.6343 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0295 | 0.0119 | 1.0152 | 0.0000 | 67 |
| A s0 | 0.0357 | 0.0156 | 0.9547 | 0.0000 | 67 |
| B s0 | 0.1320 | 0.1127 | 0.3453 | 0.1143 | 67 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0295 | 0.0119 | 1.0152 | 0.0000 | 67 |
| A s0 | 0.0861 | 0.0743 | 0.5451 | 0.0571 | 67 |
| B s0 | 0.1634 | 0.1469 | 0.0813 | 0.4286 | 67 |

## Conditions

Not evaluated: a precondition failed (§9.1).

