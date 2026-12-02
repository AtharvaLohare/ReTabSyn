# Gate 2: magic

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.1985 is not below 0.05
- A/default seed 0: parse-failure rate 0.1570 is not below 0.05
- A/model seed 1: parse-failure rate 0.1128 is not below 0.05
- A/default seed 1: parse-failure rate 0.0971 is not below 0.05
- A/model seed 2: parse-failure rate 0.1856 is not below 0.05
- A/default seed 2: parse-failure rate 0.1452 is not below 0.05
- utility sanity: B's mean primary utility 0.8081 is more than 0.01 below A's 0.8209

## Inputs

- dataset card: `configs/ar/datasets/magic.yaml` (sha256 `0120cb86d98dba6e…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/magic/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/magic/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.8208976477475588, B: 0.8081482204020949
- **FAILED**
  - A/model seed 0: parse-failure rate 0.1985 is not below 0.05
  - A/default seed 0: parse-failure rate 0.1570 is not below 0.05
  - A/model seed 1: parse-failure rate 0.1128 is not below 0.05
  - A/default seed 1: parse-failure rate 0.0971 is not below 0.05
  - A/model seed 2: parse-failure rate 0.1856 is not below 0.05
  - A/default seed 2: parse-failure rate 0.1452 is not below 0.05
  - utility sanity: B's mean primary utility 0.8081 is more than 0.01 below A's 0.8209

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.1985 | True |  |
| B/model s0 | 10000 | 0.0411 | True |  |
| A/default s0 | 10000 | 0.1570 | True |  |
| B/default s0 | 10000 | 0.0159 | True |  |
| A/model s1 | 10000 | 0.1128 | True |  |
| B/model s1 | 10000 | 0.0270 | True |  |
| A/default s1 | 10000 | 0.0971 | True |  |
| B/default s1 | 10000 | 0.0190 | True |  |
| A/model s2 | 10000 | 0.1856 | True |  |
| B/model s2 | 10000 | 0.0231 | True |  |
| A/default s2 | 10000 | 0.1452 | True |  |
| B/default s2 | 10000 | 0.0053 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0468 | 0.0231 | 0.9578 | 0.0000 | 592 |
| A s0 | 0.0565 | -0.0333 | 1.2213 | 0.0000 | 592 |
| B s0 | 0.1288 | 0.0141 | 1.0636 | 0.0036 | 592 |
| floor s1 | 0.0506 | 0.0334 | 0.8693 | 0.0000 | 363 |
| A s1 | 0.0585 | -0.0132 | 1.1352 | 0.0000 | 363 |
| B s1 | 0.1107 | 0.0803 | 0.8904 | 0.0000 | 363 |
| floor s2 | 0.0439 | 0.0237 | 0.8967 | 0.0000 | 444 |
| A s2 | 0.0498 | -0.0201 | 1.1043 | 0.0000 | 444 |
| B s2 | 0.1007 | 0.0531 | 0.7120 | 0.0052 | 444 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0468 | 0.0231 | 0.9578 | 0.0000 | 592 |
| A s0 | 0.1115 | 0.0218 | 1.0622 | 0.0000 | 592 |
| B s0 | 0.1865 | 0.0160 | 1.0438 | 0.0109 | 592 |
| floor s1 | 0.0506 | 0.0334 | 0.8693 | 0.0000 | 363 |
| A s1 | 0.1125 | 0.0738 | 0.8837 | 0.0078 | 363 |
| B s1 | 0.1520 | 0.1164 | 0.8681 | 0.0388 | 363 |
| floor s2 | 0.0439 | 0.0237 | 0.8967 | 0.0000 | 444 |
| A s2 | 0.0962 | 0.0191 | 0.8999 | 0.0052 | 444 |
| B s2 | 0.1362 | 0.0586 | 0.6048 | 0.0781 | 444 |

## Conditions

Not evaluated: a precondition failed (§9.1).

