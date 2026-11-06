# Gate 2: acs_income

**Verdict: GO**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- GO condition(s) ['a', 'b', 'c'] hold in the model setting, every seed
- strongest case: B's wMAE is at least A's + 0.02 in every seed, so ReTabSyn's DPO itself distorts association strength

## Inputs

- dataset card: `configs/ar/datasets/acs_income.yaml` (sha256 `087e6dd46101413c…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7644636482846656, B: 0.7590583576111442
- **all preconditions hold**

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0223 | True |  |
| B/model s0 | 10000 | 0.0057 | True |  |
| A/default s0 | 10000 | 0.0019 | True |  |
| B/default s0 | 10000 | 0.0017 | True |  |
| A/model s1 | 10000 | 0.0196 | True |  |
| B/model s1 | 10000 | 0.0092 | True |  |
| A/default s1 | 10000 | 0.0012 | True |  |
| B/default s1 | 10000 | 0.0068 | True |  |
| A/model s2 | 10000 | 0.0190 | True |  |
| B/model s2 | 10000 | 0.0086 | True |  |
| A/default s2 | 10000 | 0.0015 | True |  |
| B/default s2 | 10000 | 0.0046 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0491 | 0.0167 | 0.7984 | 0.0000 | 34 |
| A s0 | 0.0577 | 0.0441 | 0.7075 | 0.0000 | 34 |
| B s0 | 0.1100 | 0.0777 | 0.2347 | 0.2000 | 34 |
| floor s1 | 0.0260 | 0.0215 | 0.9864 | 0.0000 | 20 |
| A s1 | 0.0374 | 0.0374 | 0.9316 | 0.0000 | 20 |
| B s1 | 0.1308 | 0.1303 | 0.5474 | 0.0000 | 20 |
| floor s2 | 0.0229 | 0.0171 | 0.8937 | 0.0000 | 21 |
| A s2 | 0.0549 | 0.0416 | 0.7722 | 0.0000 | 21 |
| B s2 | 0.1088 | 0.0887 | 0.2600 | 0.1538 | 21 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0491 | 0.0167 | 0.7984 | 0.0000 | 34 |
| A s0 | 0.1044 | 0.1042 | 0.2221 | 0.0500 | 34 |
| B s0 | 0.1247 | 0.0894 | 0.1008 | 0.4000 | 34 |
| floor s1 | 0.0260 | 0.0215 | 0.9864 | 0.0000 | 20 |
| A s1 | 0.0862 | 0.0862 | 0.6738 | 0.0000 | 20 |
| B s1 | 0.1230 | 0.1230 | 0.4426 | 0.0000 | 20 |
| floor s2 | 0.0229 | 0.0171 | 0.8937 | 0.0000 | 21 |
| A s2 | 0.0892 | 0.0760 | 0.3286 | 0.0769 | 21 |
| B s2 | 0.1169 | 0.0900 | 0.1095 | 0.3077 | 21 |

## Conditions per seed (§9.2)

### model setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1100 | 0.0491 | True | 0.0610 | True | 1 | 0.2347 | True |
| 1 | 0.1308 | 0.0260 | True | 0.1088 | True | 1 | 0.5474 | True |
| 2 | 0.1088 | 0.0229 | True | 0.0715 | True | 1 | 0.2600 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

### default setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1247 | 0.0491 | True | 0.0727 | True | 1 | 0.1008 | True |
| 1 | 0.1230 | 0.0260 | True | 0.1015 | True | 1 | 0.4426 | True |
| 2 | 0.1169 | 0.0229 | True | 0.0728 | True | 1 | 0.1095 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

## B versus A (model setting)

| seed | A_wMAE | B_wMAE | holds |
|---|---|---|---|
| 0 | 0.0577 | 0.1100 | True |
| 1 | 0.0374 | 0.1308 | True |
| 2 | 0.0549 | 0.1088 | True |

- strongest case (B's wMAE at least A's + 0.02 in every seed): **True**

## "STOP: no problem" check

- holds: **False**

