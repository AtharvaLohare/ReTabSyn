# Gate 2: hotel_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0883 is not below 0.05
- A/model seed 1: parse-failure rate 0.0822 is not below 0.05
- A/model seed 2: parse-failure rate 0.0827 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/hotel_n6000.yaml` (sha256 `5d500578ddee7c50…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7742216252110703, B: 0.7787958702481487
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0883 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0822 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0827 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0883 | True |  |
| B/model s0 | 10000 | 0.0068 | True |  |
| A/default s0 | 10000 | 0.0097 | True |  |
| B/default s0 | 10000 | 0.0003 | True |  |
| A/model s1 | 10000 | 0.0822 | True |  |
| B/model s1 | 10000 | 0.0152 | True |  |
| A/default s1 | 10000 | 0.0073 | True |  |
| B/default s1 | 10000 | 0.0022 | True |  |
| A/model s2 | 10000 | 0.0827 | True |  |
| B/model s2 | 10000 | 0.0051 | True |  |
| A/default s2 | 10000 | 0.0082 | True |  |
| B/default s2 | 10000 | 0.0005 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0126 | 0.0030 | 0.9753 | 0.0000 | 359 |
| A s0 | 0.0289 | -0.0245 | 1.1375 | 0.0000 | 359 |
| B s0 | 0.1041 | 0.0380 | 0.2307 | 0.4577 | 357 |
| floor s1 | 0.0147 | 0.0067 | 0.9591 | 0.0000 | 400 |
| A s1 | 0.0274 | -0.0118 | 1.1328 | 0.0038 | 400 |
| B s1 | 0.1792 | 0.1036 | 0.1344 | 0.4402 | 399 |
| floor s2 | 0.0142 | 0.0061 | 0.9727 | 0.0000 | 536 |
| A s2 | 0.0299 | -0.0154 | 1.0782 | 0.0000 | 536 |
| B s2 | 0.1160 | 0.0167 | 0.6104 | 0.2248 | 528 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0126 | 0.0030 | 0.9753 | 0.0000 | 359 |
| A s0 | 0.0706 | 0.0547 | 0.5452 | 0.0421 | 359 |
| B s0 | 0.1261 | 0.0690 | 0.0000 | 0.5674 | 355 |
| floor s1 | 0.0147 | 0.0067 | 0.9591 | 0.0000 | 400 |
| A s1 | 0.0646 | 0.0534 | 0.5759 | 0.0154 | 400 |
| B s1 | 0.2201 | 0.1287 | 0.0793 | 0.4679 | 350 |
| floor s2 | 0.0142 | 0.0061 | 0.9727 | 0.0000 | 536 |
| A s2 | 0.0814 | 0.0592 | 0.5723 | 0.0399 | 536 |
| B s2 | 0.1477 | 0.0621 | 0.2559 | 0.2941 | 510 |

## Conditions

Not evaluated: a precondition failed (§9.1).

