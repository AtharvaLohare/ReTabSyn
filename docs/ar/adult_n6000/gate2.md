# Gate 2: adult_n6000

**Verdict: GO**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- GO condition(s) ['a', 'b'] hold in the model setting, every seed
- strongest case: B's wMAE is at least A's + 0.02 in every seed, so ReTabSyn's DPO itself distorts association strength

## Inputs

- dataset card: `configs/ar/datasets/adult_n6000.yaml` (sha256 `1f1f0f7af4de7a3d…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.8103618300190156, B: 0.8401434216793259
- **all preconditions hold**

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0410 | True |  |
| B/model s0 | 10000 | 0.0221 | True |  |
| A/default s0 | 10000 | 0.0026 | True |  |
| B/default s0 | 10000 | 0.0079 | True |  |
| A/model s1 | 10000 | 0.0411 | True |  |
| B/model s1 | 10000 | 0.0246 | True |  |
| A/default s1 | 10000 | 0.0036 | True |  |
| B/default s1 | 10000 | 0.0095 | True |  |
| A/model s2 | 10000 | 0.0433 | True |  |
| B/model s2 | 10000 | 0.0125 | True |  |
| A/default s2 | 10000 | 0.0047 | True |  |
| B/default s2 | 10000 | 0.0169 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0213 | 0.0143 | 0.9218 | 0.0000 | 151 |
| A s0 | 0.0513 | 0.0419 | 0.8200 | 0.0000 | 151 |
| B s0 | 0.1156 | 0.0694 | 0.6080 | 0.2381 | 148 |
| floor s1 | 0.0204 | 0.0143 | 0.9832 | 0.0000 | 89 |
| A s1 | 0.0503 | 0.0350 | 0.7700 | 0.0000 | 89 |
| B s1 | 0.0798 | 0.0249 | 0.9131 | 0.0741 | 87 |
| floor s2 | 0.0198 | 0.0080 | 0.9619 | 0.0000 | 229 |
| A s2 | 0.0465 | 0.0300 | 0.8609 | 0.0000 | 229 |
| B s2 | 0.1201 | 0.0282 | 0.3464 | 0.3604 | 224 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0213 | 0.0143 | 0.9218 | 0.0000 | 151 |
| A s0 | 0.1435 | 0.1405 | 0.2973 | 0.0769 | 151 |
| B s0 | 0.1646 | 0.1248 | 0.2056 | 0.3651 | 148 |
| floor s1 | 0.0204 | 0.0143 | 0.9832 | 0.0000 | 89 |
| A s1 | 0.1307 | 0.1280 | 0.4211 | 0.0741 | 89 |
| B s1 | 0.1367 | 0.1079 | 0.5086 | 0.1852 | 85 |
| floor s2 | 0.0198 | 0.0080 | 0.9619 | 0.0000 | 229 |
| A s2 | 0.1207 | 0.1160 | 0.3169 | 0.1316 | 229 |
| B s2 | 0.1525 | 0.0626 | 0.0968 | 0.4818 | 222 |

## Conditions per seed (§9.2)

### model setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1156 | 0.0213 | True | 0.0551 | True | 1 | 0.6080 | True |
| 1 | 0.0798 | 0.0204 | True | 0.0106 | True | 1 | 0.9131 | False |
| 2 | 0.1201 | 0.0198 | True | 0.0202 | True | 1 | 0.3464 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **False**

### default setting

| seed | B wMAE | floor wMAE | (a) B >= floor + 0.02 | B exag - floor exag | (b) |rel| >= 0.01 | sign | B retention | (c) outside [0.8, 1.25] |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.1646 | 0.0213 | True | 0.1105 | True | 1 | 0.2056 | True |
| 1 | 0.1367 | 0.0204 | True | 0.0936 | True | 1 | 0.5086 | True |
| 2 | 0.1525 | 0.0198 | True | 0.0545 | True | 1 | 0.0968 | True |

- condition (a): **True**
- condition (b): **True** (same sign in every seed, magnitude at least 0.01)
- condition (c): **True**

## B versus A (model setting)

| seed | A_wMAE | B_wMAE | holds |
|---|---|---|---|
| 0 | 0.0513 | 0.1156 | True |
| 1 | 0.0503 | 0.0798 | True |
| 2 | 0.0465 | 0.1201 | True |

- strongest case (B's wMAE at least A's + 0.02 in every seed): **True**

## "STOP: no problem" check

- holds: **False**

