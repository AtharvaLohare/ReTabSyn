# Gate 2: hotel

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0950 is not below 0.05
- B/model seed 0: parse-failure rate 0.0800 is not below 0.05
- B/default seed 0: parse-failure rate 0.0754 is not below 0.05
- A/model seed 1: parse-failure rate 0.0902 is not below 0.05
- A/model seed 2: parse-failure rate 0.0874 is not below 0.05
- B/model seed 2: parse-failure rate 0.1140 is not below 0.05
- B/default seed 2: parse-failure rate 0.0731 is not below 0.05
- utility sanity: B's mean primary utility 0.7563 is more than 0.01 below A's 0.7756

## Inputs

- dataset card: `configs/ar/datasets/hotel.yaml` (sha256 `98b4371f4959ac80…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/hotel/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/hotel/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7755917171381798, B: 0.7562957001768029
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0950 is not below 0.05
  - B/model seed 0: parse-failure rate 0.0800 is not below 0.05
  - B/default seed 0: parse-failure rate 0.0754 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0902 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0874 is not below 0.05
  - B/model seed 2: parse-failure rate 0.1140 is not below 0.05
  - B/default seed 2: parse-failure rate 0.0731 is not below 0.05
  - utility sanity: B's mean primary utility 0.7563 is more than 0.01 below A's 0.7756

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0950 | True |  |
| B/model s0 | 10000 | 0.0800 | True |  |
| A/default s0 | 10000 | 0.0124 | True |  |
| B/default s0 | 10000 | 0.0754 | True |  |
| A/model s1 | 10000 | 0.0902 | True |  |
| B/model s1 | 10000 | 0.0356 | True |  |
| A/default s1 | 10000 | 0.0098 | True |  |
| B/default s1 | 10000 | 0.0125 | True |  |
| A/model s2 | 10000 | 0.0874 | True |  |
| B/model s2 | 10000 | 0.1140 | True |  |
| A/default s2 | 10000 | 0.0083 | True |  |
| B/default s2 | 10000 | 0.0731 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0264 | 0.0150 | 0.8829 | 0.0000 | 165 |
| A s0 | 0.0270 | -0.0143 | 1.1237 | 0.0000 | 165 |
| B s0 | 0.1220 | 0.0386 | 0.2875 | 0.4667 | 165 |
| floor s1 | 0.0376 | 0.0283 | 0.8808 | 0.0000 | 222 |
| A s1 | 0.0382 | -0.0003 | 1.1353 | 0.0000 | 222 |
| B s1 | 0.1883 | 0.0983 | 0.1764 | 0.2897 | 193 |
| floor s2 | 0.0247 | 0.0143 | 0.9225 | 0.0000 | 144 |
| A s2 | 0.0338 | -0.0210 | 1.0938 | 0.0000 | 144 |
| B s2 | 0.0914 | 0.0211 | 0.4395 | 0.3131 | 144 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0264 | 0.0150 | 0.8829 | 0.0000 | 165 |
| A s0 | 0.0531 | 0.0339 | 0.6959 | 0.0000 | 165 |
| B s0 | 0.1323 | 0.0450 | 0.1291 | 0.4583 | 164 |
| floor s1 | 0.0376 | 0.0283 | 0.8808 | 0.0000 | 222 |
| A s1 | 0.0759 | 0.0597 | 0.7607 | 0.0000 | 222 |
| B s1 | 0.2355 | 0.1303 | 0.0397 | 0.5333 | 190 |
| floor s2 | 0.0247 | 0.0143 | 0.9225 | 0.0000 | 144 |
| A s2 | 0.0723 | 0.0247 | 0.8045 | 0.0000 | 144 |
| B s2 | 0.1126 | 0.0433 | 0.2060 | 0.3673 | 141 |

## Conditions

Not evaluated: a precondition failed (§9.1).

