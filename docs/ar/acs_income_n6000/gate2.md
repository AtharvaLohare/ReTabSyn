# Gate 2: acs_income_n6000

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

- dataset card: `configs/ar/datasets/acs_income_n6000.yaml` (sha256 `c124e8d4182ad4c0…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.7671072062513375, B: 0.7746571037066231
- **all preconditions hold**

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0204 | True |  |
| B/model s0 | 10000 | 0.0009 | True |  |
| A/default s0 | 10000 | 0.0007 | True |  |
| B/default s0 | 10000 | 0.0000 | True |  |
| A/model s1 | 10000 | 0.0182 | True |  |
| B/model s1 | 10000 | 0.0007 | True |  |
| A/default s1 | 10000 | 0.0015 | True |  |
| B/default s1 | 10000 | 0.0000 | True |  |
| A/model s2 | 10000 | 0.0201 | True |  |
| B/model s2 | 10000 | 0.0009 | True |  |
| A/default s2 | 10000 | 0.0008 | True |  |
| B/default s2 | 10000 | 0.0002 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0154 | 0.0008 | 0.9825 | 0.0000 | 86 |
| A s0 | 0.0319 | 0.0082 | 0.9575 | 0.0000 | 86 |
| B s0 | 0.1525 | 0.0763 | 0.5703 | 0.0488 | 86 |
| floor s1 | 0.0189 | 0.0159 | 0.9662 | 0.0000 | 59 |
| A s1 | 0.0311 | 0.0232 | 0.9420 | 0.0000 | 59 |
| B s1 | 0.1395 | 0.1311 | 0.0801 | 0.3478 | 59 |
| floor s2 | 0.0159 | 0.0031 | 0.9729 | 0.0000 | 92 |
| A s2 | 0.0221 | 0.0050 | 0.9537 | 0.0256 | 92 |
| B s2 | 0.1153 | 0.0868 | 0.5554 | 0.1538 | 92 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0154 | 0.0008 | 0.9825 | 0.0000 | 86 |
| A s0 | 0.0810 | 0.0689 | 0.5208 | 0.1951 | 86 |
| B s0 | 0.1913 | 0.1176 | 0.3009 | 0.0500 | 85 |
| floor s1 | 0.0189 | 0.0159 | 0.9662 | 0.0000 | 59 |
| A s1 | 0.0887 | 0.0875 | 0.3534 | 0.0000 | 59 |
| B s1 | 0.1949 | 0.1331 | 0.0148 | 0.6087 | 58 |
| floor s2 | 0.0159 | 0.0031 | 0.9729 | 0.0000 | 92 |
| A s2 | 0.0743 | 0.0692 | 0.5406 | 0.1026 | 92 |
| B s2 | 0.1719 | 0.1321 | 0.2459 | 0.1842 | 90 |

## Conditions per seed (§9.2)

### model setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1525 | 0.0154 | True | 0.0755 | True | 1 | 0.5703 | True |
| 1 | 0.1395 | 0.0189 | True | 0.1152 | True | 1 | 0.0801 | True |
| 2 | 0.1153 | 0.0159 | True | 0.0837 | True | 1 | 0.5554 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

### default setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1913 | 0.0154 | True | 0.1168 | True | 1 | 0.3009 | True |
| 1 | 0.1949 | 0.0189 | True | 0.1172 | True | 1 | 0.0148 | True |
| 2 | 0.1719 | 0.0159 | True | 0.1290 | True | 1 | 0.2459 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

## B versus A (model setting)

| seed | A_wMAE | B_wMAE | holds |
|---|---|---|---|
| 0 | 0.0319 | 0.1525 | True |
| 1 | 0.0311 | 0.1395 | True |
| 2 | 0.0221 | 0.1153 | True |

- strongest case (B's wMAE at least A's + 0.02 in every seed): **True**

## "STOP: no problem" check

- holds: **False**

