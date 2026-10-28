# Gate 2: bank

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- A/model seed 0: parse-failure rate 0.0638 is not below 0.05
- A/model seed 1: parse-failure rate 0.0680 is not below 0.05
- A/model seed 2: parse-failure rate 0.0728 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/bank.yaml` (sha256 `5f97067c489a43c5…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.6641745427499307, B: 0.6808191610709168
- **FAILED**
  - A/model seed 0: parse-failure rate 0.0638 is not below 0.05
  - A/model seed 1: parse-failure rate 0.0680 is not below 0.05
  - A/model seed 2: parse-failure rate 0.0728 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0638 | True |  |
| B/model s0 | 10000 | 0.0204 | True |  |
| A/default s0 | 10000 | 0.0065 | True |  |
| B/default s0 | 10000 | 0.0112 | True |  |
| A/model s1 | 10000 | 0.0680 | True |  |
| B/model s1 | 10000 | 0.0122 | True |  |
| A/default s1 | 10000 | 0.0074 | True |  |
| B/default s1 | 10000 | 0.0053 | True |  |
| A/model s2 | 10000 | 0.0728 | True |  |
| B/model s2 | 10000 | 0.0383 | True |  |
| A/default s2 | 10000 | 0.0085 | True |  |
| B/default s2 | 10000 | 0.0244 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0392 | 0.0123 | 1.0201 | 0.0000 | 88 |
| A s0 | 0.0336 | 0.0052 | 1.0120 | 0.0000 | 88 |
| B s0 | 0.1699 | 0.1560 | 0.1390 | 0.3400 | 88 |
| floor s1 | 0.0633 | 0.0279 | 0.7027 | 0.0000 | 77 |
| A s1 | 0.0644 | 0.0184 | 0.7846 | 0.0000 | 77 |
| B s1 | 0.1350 | 0.0922 | 0.3875 | 0.1905 | 77 |
| floor s2 | 0.0388 | 0.0262 | 0.8019 | 0.0000 | 85 |
| A s2 | 0.0409 | 0.0093 | 0.9506 | 0.0000 | 85 |
| B s2 | 0.1274 | 0.0843 | 0.1801 | 0.2917 | 85 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0392 | 0.0123 | 1.0201 | 0.0000 | 88 |
| A s0 | 0.0905 | 0.0890 | 0.5325 | 0.0000 | 88 |
| B s0 | 0.1895 | 0.1756 | 0.0678 | 0.4800 | 87 |
| floor s1 | 0.0633 | 0.0279 | 0.7027 | 0.0000 | 77 |
| A s1 | 0.1010 | 0.0887 | 0.4038 | 0.0000 | 77 |
| B s1 | 0.1524 | 0.1050 | 0.3119 | 0.2619 | 77 |
| floor s2 | 0.0388 | 0.0262 | 0.8019 | 0.0000 | 85 |
| A s2 | 0.0870 | 0.0705 | 0.6132 | 0.0208 | 85 |
| B s2 | 0.1389 | 0.0877 | 0.0708 | 0.5000 | 85 |

## Conditions

Not evaluated: a precondition failed (§9.1).

