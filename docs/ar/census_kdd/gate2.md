# Gate 2: census_kdd

**Verdict: GO**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- GO condition(s) ['a', 'c'] hold in the model setting, every seed
- strongest case: B's wMAE is at least A's + 0.02 in every seed, so ReTabSyn's DPO itself distorts association strength

## Inputs

- dataset card: `configs/ar/datasets/census_kdd.yaml` (sha256 `78541223c23bf14e…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.760342071578329, B: 0.7643436219834507
- **all preconditions hold**

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0490 | True |  |
| B/model s0 | 10000 | 0.0131 | True |  |
| A/default s0 | 10000 | 0.0095 | True |  |
| B/default s0 | 10000 | 0.0027 | True |  |
| A/model s1 | 10000 | 0.0490 | True |  |
| B/model s1 | 10000 | 0.0194 | True |  |
| A/default s1 | 10000 | 0.0094 | True |  |
| B/default s1 | 10000 | 0.0163 | True |  |
| A/model s2 | 10000 | 0.0492 | True |  |
| B/model s2 | 10000 | 0.0117 | True |  |
| A/default s2 | 10000 | 0.0103 | True |  |
| B/default s2 | 10000 | 0.0048 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0356 | 0.0195 | 0.8954 | 0.0000 | 163 |
| A s0 | 0.0390 | 0.0199 | 0.9051 | 0.0000 | 163 |
| B s0 | 0.1293 | 0.1217 | 0.2341 | 0.1750 | 163 |
| floor s1 | 0.0374 | 0.0337 | 0.7742 | 0.0000 | 167 |
| A s1 | 0.0559 | 0.0482 | 0.7066 | 0.0000 | 167 |
| B s1 | 0.1106 | 0.0341 | 0.3897 | 0.2727 | 167 |
| floor s2 | 0.0320 | 0.0255 | 0.8597 | 0.0000 | 288 |
| A s2 | 0.0510 | 0.0392 | 0.7450 | 0.0120 | 288 |
| B s2 | 0.0940 | 0.0561 | 0.3224 | 0.2711 | 288 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0356 | 0.0195 | 0.8954 | 0.0000 | 163 |
| A s0 | 0.0922 | 0.0885 | 0.4235 | 0.0625 | 163 |
| B s0 | 0.1500 | 0.1385 | 0.1447 | 0.3750 | 163 |
| floor s1 | 0.0374 | 0.0337 | 0.7742 | 0.0000 | 167 |
| A s1 | 0.1245 | 0.1194 | 0.2615 | 0.1616 | 167 |
| B s1 | 0.1491 | 0.0782 | 0.1826 | 0.3434 | 167 |
| floor s2 | 0.0320 | 0.0255 | 0.8597 | 0.0000 | 288 |
| A s2 | 0.1160 | 0.1142 | 0.3102 | 0.0783 | 288 |
| B s2 | 0.1133 | 0.0889 | 0.1789 | 0.3916 | 288 |

## Conditions per seed (§9.2)

### model setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1293 | 0.0356 | True | 0.1022 | True | 1 | 0.2341 | True |
| 1 | 0.1106 | 0.0374 | True | 0.0004 | False | 1 | 0.3897 | True |
| 2 | 0.0940 | 0.0320 | True | 0.0306 | True | 1 | 0.3224 | True |

- condition (a): **True**
- condition (b): **False** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

### default setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1500 | 0.0356 | True | 0.1190 | True | 1 | 0.1447 | True |
| 1 | 0.1491 | 0.0374 | True | 0.0445 | True | 1 | 0.1826 | True |
| 2 | 0.1133 | 0.0320 | True | 0.0634 | True | 1 | 0.1789 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

## B versus A (model setting)

| seed | A_wMAE | B_wMAE | holds |
|---|---|---|---|
| 0 | 0.0390 | 0.1293 | True |
| 1 | 0.0559 | 0.1106 | True |
| 2 | 0.0510 | 0.0940 | True |

- strongest case (B's wMAE at least A's + 0.02 in every seed): **True**

## "STOP: no problem" check

- holds: **False**

