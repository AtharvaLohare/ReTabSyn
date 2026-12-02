# Gate 2: htru2_n6000

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- B/model seed 0: parse-failure rate 0.7787 is not below 0.05
- B/default seed 0: parse-failure rate 0.6216 is not below 0.05
- B/model seed 1: parse-failure rate 0.9011 is not below 0.05
- B/default seed 1: parse-failure rate 0.8890 is not below 0.05
- B/model seed 2: parse-failure rate 0.7831 is not below 0.05
- B/default seed 2: parse-failure rate 0.7456 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/htru2_n6000.yaml` (sha256 `c8d160419f1e9813…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/htru2_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/htru2_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.9527783699021938, B: 0.9502145508388464
- **FAILED**
  - B/model seed 0: parse-failure rate 0.7787 is not below 0.05
  - B/default seed 0: parse-failure rate 0.6216 is not below 0.05
  - B/model seed 1: parse-failure rate 0.9011 is not below 0.05
  - B/default seed 1: parse-failure rate 0.8890 is not below 0.05
  - B/model seed 2: parse-failure rate 0.7831 is not below 0.05
  - B/default seed 2: parse-failure rate 0.7456 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0114 | True |  |
| B/model s0 | 10000 | 0.7787 | True |  |
| A/default s0 | 10000 | 0.0017 | True |  |
| B/default s0 | 10000 | 0.6216 | True |  |
| A/model s1 | 10000 | 0.0118 | True |  |
| B/model s1 | 10000 | 0.9011 | True |  |
| A/default s1 | 10000 | 0.0015 | True |  |
| B/default s1 | 10000 | 0.8890 | True |  |
| A/model s2 | 10000 | 0.0119 | True |  |
| B/model s2 | 10000 | 0.7831 | True |  |
| A/default s2 | 10000 | 0.0006 | True |  |
| B/default s2 | 10000 | 0.7456 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0242 | 0.0031 | 0.9645 | 0.0000 | 228 |
| A s0 | 0.0434 | -0.0199 | 1.2361 | 0.0000 | 228 |
| B s0 | 0.1546 | 0.0328 | 0.8118 | 0.0240 | 228 |
| floor s1 | 0.0237 | -0.0015 | 1.0003 | 0.0000 | 298 |
| A s1 | 0.0712 | -0.0531 | 1.4752 | 0.0000 | 298 |
| B s1 | 0.1579 | -0.0652 | 1.2641 | 0.0294 | 298 |
| floor s2 | 0.0257 | 0.0031 | 0.9592 | 0.0000 | 256 |
| A s2 | 0.0462 | -0.0272 | 1.2491 | 0.0000 | 256 |
| B s2 | 0.1441 | -0.0195 | 1.2495 | 0.0657 | 256 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0242 | 0.0031 | 0.9645 | 0.0000 | 228 |
| A s0 | 0.0551 | 0.0175 | 1.0862 | 0.0080 | 228 |
| B s0 | 0.1841 | 0.0490 | 0.5090 | 0.0880 | 228 |
| floor s1 | 0.0237 | -0.0015 | 1.0003 | 0.0000 | 298 |
| A s1 | 0.0795 | -0.0123 | 1.2724 | 0.0147 | 298 |
| B s1 | 0.1970 | -0.0890 | 1.3254 | 0.0539 | 297 |
| floor s2 | 0.0257 | 0.0031 | 0.9592 | 0.0000 | 256 |
| A s2 | 0.0619 | 0.0139 | 1.1335 | 0.0146 | 256 |
| B s2 | 0.1925 | -0.0225 | 1.2300 | 0.0763 | 250 |

## Conditions

Not evaluated: a precondition failed (§9.1).

