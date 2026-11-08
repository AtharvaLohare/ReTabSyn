# Gate 2: credit_default_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 1: parse-failure rate 0.1274 is not below 0.05
- A/default seed 1: parse-failure rate 0.1087 is not below 0.05
- A/model seed 2: parse-failure rate 0.0881 is not below 0.05
- A/default seed 2: parse-failure rate 0.0781 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/credit_default_n6000.yaml` (sha256 `f68f27930fd2a7a6…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.707777701585622, B: 0.7000563713623008
- **FAILED**
  - A/model seed 1: parse-failure rate 0.1274 is not below 0.05
  - A/default seed 1: parse-failure rate 0.1087 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0881 is not below 0.05
  - A/default seed 2: parse-failure rate 0.0781 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0328 | True |  |
| B/model s0 | 10000 | 0.0052 | True |  |
| A/default s0 | 10000 | 0.0098 | True |  |
| B/default s0 | 10000 | 0.0013 | True |  |
| A/model s1 | 10000 | 0.1274 | True |  |
| B/model s1 | 10000 | 0.0034 | True |  |
| A/default s1 | 10000 | 0.1087 | True |  |
| B/default s1 | 10000 | 0.0002 | True |  |
| A/model s2 | 10000 | 0.0881 | True |  |
| B/model s2 | 10000 | 0.0029 | True |  |
| A/default s2 | 10000 | 0.0781 | True |  |
| B/default s2 | 10000 | 0.0026 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0204 | 0.0085 | 0.9644 | 0.0000 | 515 |
| A s0 | 0.0261 | 0.0167 | 0.9173 | 0.0000 | 515 |
| B s0 | 0.1723 | 0.1685 | 0.1696 | 0.2249 | 514 |
| floor s1 | 0.0193 | -0.0043 | 1.0286 | 0.0000 | 473 |
| A s1 | 0.0243 | 0.0107 | 0.9804 | 0.0000 | 473 |
| B s1 | 0.1503 | 0.1202 | 0.2503 | 0.1462 | 473 |
| floor s2 | 0.0220 | 0.0092 | 0.9313 | 0.0000 | 375 |
| A s2 | 0.0305 | 0.0215 | 0.8969 | 0.0000 | 375 |
| B s2 | 0.1306 | 0.1140 | 0.3866 | 0.1061 | 375 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0204 | 0.0085 | 0.9644 | 0.0000 | 515 |
| A s0 | 0.1274 | 0.1271 | 0.3939 | 0.0138 | 515 |
| B s0 | 0.2114 | 0.2066 | 0.0256 | 0.5917 | 514 |
| floor s1 | 0.0193 | -0.0043 | 1.0286 | 0.0000 | 473 |
| A s1 | 0.1195 | 0.1189 | 0.4143 | 0.0158 | 473 |
| B s1 | 0.1861 | 0.1632 | 0.0410 | 0.5622 | 465 |
| floor s2 | 0.0220 | 0.0092 | 0.9313 | 0.0000 | 375 |
| A s2 | 0.1253 | 0.1242 | 0.3659 | 0.0204 | 375 |
| B s2 | 0.1789 | 0.1752 | 0.0945 | 0.3224 | 375 |

## Conditions

Not evaluated: a precondition failed (§9.1).

