# Gate 2: htru2

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.1121 is not below 0.05
- A/default seed 0: parse-failure rate 0.0688 is not below 0.05
- B/model seed 0: parse-failure rate 0.5497 is not below 0.05
- B/default seed 0: parse-failure rate 0.3153 is not below 0.05
- B/model seed 1: parse-failure rate 0.2998 is not below 0.05
- B/default seed 1: parse-failure rate 0.1502 is not below 0.05
- A/model seed 2: parse-failure rate 0.1044 is not below 0.05
- A/default seed 2: parse-failure rate 0.0748 is not below 0.05
- B/model seed 2: parse-failure rate 0.6260 is not below 0.05
- B/default seed 2: parse-failure rate 0.4681 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/htru2.yaml` (sha256 `66a953a1113d44c9…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.9546863381549787, B: 0.9491932291555477
- **FAILED**
  - A/model seed 0: parse-failure rate 0.1121 is not below 0.05
  - A/default seed 0: parse-failure rate 0.0688 is not below 0.05
  - B/model seed 0: parse-failure rate 0.5497 is not below 0.05
  - B/default seed 0: parse-failure rate 0.3153 is not below 0.05
  - B/model seed 1: parse-failure rate 0.2998 is not below 0.05
  - B/default seed 1: parse-failure rate 0.1502 is not below 0.05
  - A/model seed 2: parse-failure rate 0.1044 is not below 0.05
  - A/default seed 2: parse-failure rate 0.0748 is not below 0.05
  - B/model seed 2: parse-failure rate 0.6260 is not below 0.05
  - B/default seed 2: parse-failure rate 0.4681 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.1121 | True |  |
| B/model s0 | 10000 | 0.5497 | True |  |
| A/default s0 | 10000 | 0.0688 | True |  |
| B/default s0 | 10000 | 0.3153 | True |  |
| A/model s1 | 10000 | 0.0500 | True |  |
| B/model s1 | 10000 | 0.2998 | True |  |
| A/default s1 | 10000 | 0.0186 | True |  |
| B/default s1 | 10000 | 0.1502 | True |  |
| A/model s2 | 10000 | 0.1044 | True |  |
| B/model s2 | 10000 | 0.6260 | True |  |
| A/default s2 | 10000 | 0.0748 | True |  |
| B/default s2 | 10000 | 0.4681 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0485 | 0.0368 | 0.7523 | 0.0000 | 238 |
| A s0 | 0.0596 | 0.0114 | 1.0437 | 0.0000 | 238 |
| B s0 | 0.1680 | 0.0389 | 0.5446 | 0.0780 | 238 |
| floor s1 | 0.0467 | 0.0144 | 0.9490 | 0.0000 | 297 |
| A s1 | 0.0813 | -0.0376 | 1.5449 | 0.0000 | 297 |
| B s1 | 0.1722 | 0.0073 | 1.2580 | 0.0708 | 295 |
| floor s2 | 0.0475 | 0.0323 | 0.8192 | 0.0000 | 284 |
| A s2 | 0.0555 | 0.0052 | 1.1434 | 0.0000 | 284 |
| B s2 | 0.1787 | 0.0024 | 0.4309 | 0.2035 | 281 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0485 | 0.0368 | 0.7523 | 0.0000 | 238 |
| A s0 | 0.0925 | 0.0488 | 0.9226 | 0.0213 | 238 |
| B s0 | 0.2084 | 0.0350 | 0.3077 | 0.2950 | 236 |
| floor s1 | 0.0467 | 0.0144 | 0.9490 | 0.0000 | 297 |
| A s1 | 0.1207 | -0.0268 | 1.5406 | 0.0140 | 297 |
| B s1 | 0.2065 | 0.0225 | 0.8577 | 0.1651 | 294 |
| floor s2 | 0.0475 | 0.0323 | 0.8192 | 0.0000 | 284 |
| A s2 | 0.0795 | 0.0389 | 1.0075 | 0.0000 | 284 |
| B s2 | 0.2010 | -0.0221 | 0.0577 | 0.5333 | 250 |

## Conditions

Not evaluated: a precondition failed (§9.1).

