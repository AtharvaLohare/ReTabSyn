# Gate 2: adult

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- B/model seed 0: parse-failure rate 0.0679 is not below 0.05
- B/default seed 0: parse-failure rate 0.0521 is not below 0.05
- B/model seed 1: parse-failure rate 0.1454 is not below 0.05
- B/default seed 1: parse-failure rate 0.1245 is not below 0.05
- B/model seed 2: parse-failure rate 0.0868 is not below 0.05
- B/default seed 2: parse-failure rate 0.0618 is not below 0.05

## Inputs

- dataset card: `configs/ar/datasets/adult.yaml` (sha256 `3b348862e661b136…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.8017383622866107, B: 0.8259912710434998
- **FAILED**
  - B/model seed 0: parse-failure rate 0.0679 is not below 0.05
  - B/default seed 0: parse-failure rate 0.0521 is not below 0.05
  - B/model seed 1: parse-failure rate 0.1454 is not below 0.05
  - B/default seed 1: parse-failure rate 0.1245 is not below 0.05
  - B/model seed 2: parse-failure rate 0.0868 is not below 0.05
  - B/default seed 2: parse-failure rate 0.0618 is not below 0.05

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0439 | True |  |
| B/model s0 | 10000 | 0.0679 | True |  |
| A/default s0 | 10000 | 0.0054 | True |  |
| B/default s0 | 10000 | 0.0521 | True |  |
| A/model s1 | 10000 | 0.0492 | True |  |
| B/model s1 | 10000 | 0.1454 | True |  |
| A/default s1 | 10000 | 0.0043 | True |  |
| B/default s1 | 10000 | 0.1245 | True |  |
| A/model s2 | 10000 | 0.0432 | True |  |
| B/model s2 | 10000 | 0.0868 | True |  |
| A/default s2 | 10000 | 0.0054 | True |  |
| B/default s2 | 10000 | 0.0618 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0295 | 0.0119 | 1.0152 | 0.0000 | 67 |
| A s0 | 0.0357 | 0.0156 | 0.9547 | 0.0000 | 67 |
| B s0 | 0.1464 | 0.0254 | 0.8209 | 0.1471 | 66 |
| floor s1 | 0.0348 | 0.0160 | 0.9296 | 0.0000 | 88 |
| A s1 | 0.0497 | 0.0283 | 0.9639 | 0.0000 | 88 |
| B s1 | 0.1377 | 0.1244 | 0.1584 | 0.2439 | 88 |
| floor s2 | 0.0393 | 0.0109 | 0.8968 | 0.0000 | 97 |
| A s2 | 0.0450 | 0.0225 | 0.8753 | 0.0000 | 97 |
| B s2 | 0.0981 | 0.0735 | 0.5492 | 0.0909 | 97 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0295 | 0.0119 | 1.0152 | 0.0000 | 67 |
| A s0 | 0.0861 | 0.0743 | 0.5451 | 0.0571 | 67 |
| B s0 | 0.1559 | 0.0529 | 0.5009 | 0.1818 | 65 |
| floor s1 | 0.0348 | 0.0160 | 0.9296 | 0.0000 | 88 |
| A s1 | 0.0903 | 0.0851 | 0.5485 | 0.0732 | 88 |
| B s1 | 0.1658 | 0.1373 | 0.1139 | 0.2927 | 88 |
| floor s2 | 0.0393 | 0.0109 | 0.8968 | 0.0000 | 97 |
| A s2 | 0.0942 | 0.0874 | 0.4118 | 0.0364 | 97 |
| B s2 | 0.1176 | 0.0964 | 0.5271 | 0.1091 | 97 |

## Conditions

Not evaluated: a precondition failed (§9.1).

