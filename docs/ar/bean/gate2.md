# Gate 2: bean

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.1445 is not below 0.05
- B/model seed 0: parse-failure rate 0.9494 is not below 0.05
- B/default seed 0: parse-failure rate 0.9322 is not below 0.05
- A/model seed 1: parse-failure rate 0.1636 is not below 0.05
- A/default seed 1: parse-failure rate 0.0518 is not below 0.05
- B/model seed 1: parse-failure rate 0.9797 is not below 0.05
- B/default seed 1: parse-failure rate 0.9694 is not below 0.05
- A/model seed 2: parse-failure rate 0.1589 is not below 0.05
- B/model seed 2: parse-failure rate 0.9434 is not below 0.05
- B/default seed 2: parse-failure rate 0.9263 is not below 0.05
- utility sanity: B's mean primary utility 0.9612 is more than 0.01 below A's 0.9777

## Inputs

- dataset card: `configs/ar/datasets/bean.yaml` (sha256 `632ee07de06bac96…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bean/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bean/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bean/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bean/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.9777486342883579, B: 0.9611777541995687
- **FAILED**
  - A/model seed 0: parse-failure rate 0.1445 is not below 0.05
  - B/model seed 0: parse-failure rate 0.9494 is not below 0.05
  - B/default seed 0: parse-failure rate 0.9322 is not below 0.05
  - A/model seed 1: parse-failure rate 0.1636 is not below 0.05
  - A/default seed 1: parse-failure rate 0.0518 is not below 0.05
  - B/model seed 1: parse-failure rate 0.9797 is not below 0.05
  - B/default seed 1: parse-failure rate 0.9694 is not below 0.05
  - A/model seed 2: parse-failure rate 0.1589 is not below 0.05
  - B/model seed 2: parse-failure rate 0.9434 is not below 0.05
  - B/default seed 2: parse-failure rate 0.9263 is not below 0.05
  - utility sanity: B's mean primary utility 0.9612 is more than 0.01 below A's 0.9777

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.1445 | True |  |
| B/model s0 | 10000 | 0.9494 | True |  |
| A/default s0 | 10000 | 0.0406 | True |  |
| B/default s0 | 10000 | 0.9322 | True |  |
| A/model s1 | 10000 | 0.1636 | True |  |
| B/model s1 | 10000 | 0.9797 | True |  |
| A/default s1 | 10000 | 0.0518 | True |  |
| B/default s1 | 10000 | 0.9694 | True |  |
| A/model s2 | 10000 | 0.1589 | True |  |
| B/model s2 | 10000 | 0.9434 | True |  |
| A/default s2 | 10000 | 0.0400 | True |  |
| B/default s2 | 10000 | 0.9263 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0440 | 0.0142 | 0.9373 | 0.0000 | 1354 |
| A s0 | 0.0836 | -0.0646 | 1.5444 | 0.0000 | 1354 |
| B s0 | 0.1798 | -0.0276 | 1.2850 | 0.0512 | 1348 |
| floor s1 | 0.0496 | 0.0143 | 1.0359 | 0.0000 | 1221 |
| A s1 | 0.1117 | -0.0900 | 1.7631 | 0.0000 | 1221 |
| B s1 | 0.2292 | -0.0540 | 1.5692 | 0.0363 | 1216 |
| floor s2 | 0.0453 | 0.0129 | 0.9647 | 0.0000 | 1344 |
| A s2 | 0.1124 | -0.0885 | 1.7966 | 0.0014 | 1344 |
| B s2 | 0.1827 | -0.0527 | 1.5726 | 0.0071 | 1343 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0440 | 0.0142 | 0.9373 | 0.0000 | 1354 |
| A s0 | 0.0844 | -0.0265 | 1.2482 | 0.0000 | 1354 |
| B s0 | 0.1930 | -0.0045 | 1.0696 | 0.0985 | 1335 |
| floor s1 | 0.0496 | 0.0143 | 1.0359 | 0.0000 | 1221 |
| A s1 | 0.1118 | -0.0598 | 1.5786 | 0.0015 | 1221 |
| B s1 | 0.2510 | -0.0553 | 1.4620 | 0.0796 | 1205 |
| floor s2 | 0.0453 | 0.0129 | 0.9647 | 0.0000 | 1344 |
| A s2 | 0.1150 | -0.0498 | 1.5665 | 0.0014 | 1344 |
| B s2 | 0.2123 | -0.0493 | 1.5440 | 0.0243 | 1338 |

## Conditions

Not evaluated: a precondition failed (§9.1).

