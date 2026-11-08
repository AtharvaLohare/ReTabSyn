# Gate 2: credit_default

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 1: parse-failure rate 0.0716 is not below 0.05
- A/default seed 1: parse-failure rate 0.0629 is not below 0.05
- utility sanity: B's mean primary utility 0.6686 is more than 0.01 below A's 0.7018

## Inputs

- dataset card: `configs/ar/datasets/credit_default.yaml` (sha256 `fa802d8330a26b54…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7018259612637996, B: 0.6685535283928353
- **FAILED**
  - A/model seed 1: parse-failure rate 0.0716 is not below 0.05
  - A/default seed 1: parse-failure rate 0.0629 is not below 0.05
  - utility sanity: B's mean primary utility 0.6686 is more than 0.01 below A's 0.7018

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0386 | True |  |
| B/model s0 | 10000 | 0.0107 | True |  |
| A/default s0 | 10000 | 0.0287 | True |  |
| B/default s0 | 10000 | 0.0052 | True |  |
| A/model s1 | 10000 | 0.0716 | True |  |
| B/model s1 | 10000 | 0.0246 | True |  |
| A/default s1 | 10000 | 0.0629 | True |  |
| B/default s1 | 10000 | 0.0217 | True |  |
| A/model s2 | 10000 | 0.0341 | True |  |
| B/model s2 | 10000 | 0.0035 | True |  |
| A/default s2 | 10000 | 0.0116 | True |  |
| B/default s2 | 10000 | 0.0006 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0399 | 0.0079 | 0.9563 | 0.0000 | 471 |
| A s0 | 0.0383 | 0.0039 | 0.9857 | 0.0000 | 471 |
| B s0 | 0.0952 | 0.0898 | 0.4732 | 0.0729 | 471 |
| floor s1 | 0.0332 | 0.0041 | 0.9697 | 0.0000 | 294 |
| A s1 | 0.0336 | 0.0030 | 1.0619 | 0.0000 | 294 |
| B s1 | 0.1157 | 0.0995 | 0.3957 | 0.0984 | 294 |
| floor s2 | 0.0325 | 0.0217 | 0.8393 | 0.0000 | 455 |
| A s2 | 0.0322 | 0.0164 | 0.9529 | 0.0000 | 455 |
| B s2 | 0.1344 | 0.1322 | 0.2623 | 0.2042 | 455 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0399 | 0.0079 | 0.9563 | 0.0000 | 471 |
| A s0 | 0.0849 | 0.0766 | 0.6227 | 0.0000 | 471 |
| B s0 | 0.1309 | 0.1278 | 0.3026 | 0.1979 | 471 |
| floor s1 | 0.0332 | 0.0041 | 0.9697 | 0.0000 | 294 |
| A s1 | 0.0761 | 0.0729 | 0.6374 | 0.0164 | 294 |
| B s1 | 0.1469 | 0.1356 | 0.1797 | 0.2732 | 294 |
| floor s2 | 0.0325 | 0.0217 | 0.8393 | 0.0000 | 455 |
| A s2 | 0.0891 | 0.0882 | 0.5594 | 0.0000 | 455 |
| B s2 | 0.1620 | 0.1596 | 0.1254 | 0.3529 | 455 |

## Conditions

Not evaluated: a precondition failed (§9.1).

