# Gate 2: wilt

**Verdict: STOP: precondition failed**

Protocol §9, applied mechanically to **target rules, model setting**, with the
default setting reported alongside (§9.2). Thresholds were fixed before any result
and are the same for every dataset (§13 G9). The two settled readings are used:
exaggeration is measured relative to the floor (Q2), and condition (c) must hold in
every seed (Q3).

## Verdict reasons

- B/model seed 0: parse-failure rate 0.1006 is not below 0.05
- B/model seed 1: parse-failure rate 0.0612 is not below 0.05
- utility sanity: B's mean primary utility 0.7044 is more than 0.01 below A's 0.8882

## Inputs

- dataset card: `configs/ar/datasets/wilt.yaml` (sha256 `6df18f1f15d06f07…`)
- seeds: [0, 1, 2]
- every number below was recomputed from the saved samples by `python -m assoc.gate2`,
  not read from a score file.

- `A_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s0/samples/A_default`
- `A_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s1/samples/A_default`
- `A_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s2/samples/A_default`
- `A_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s0/samples/A_model`
- `A_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s1/samples/A_model`
- `A_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s2/samples/A_model`
- `B_default_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s0/samples/B_default`
- `B_default_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s1/samples/B_default`
- `B_default_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s2/samples/B_default`
- `B_model_s0`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s0/samples/B_model`
- `B_model_s1`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s1/samples/B_model`
- `B_model_s2`: `/u/student/2023/es23btech11010/ReTabSyn/runs/wilt/phase1/s2/samples/B_model`
- `rules_s0`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/wilt/rules/s0`
- `rules_s1`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/wilt/rules/s1`
- `rules_s2`: `/u/student/2023/es23btech11010/ReTabSyn/results/ar/wilt/rules/s2`

## Preconditions (§9.1)

- tables verified: 12 of 12, each needing exactly 10000 rows
- parse-failure rate below 0.05 in every table (S55)
- utility sanity: B's mean primary utility may not fall more than 0.01 below A's. A: 0.8881820752049759, B: 0.7044229905702739
- **FAILED**
  - B/model seed 0: parse-failure rate 0.1006 is not below 0.05
  - B/model seed 1: parse-failure rate 0.0612 is not below 0.05
  - utility sanity: B's mean primary utility 0.7044 is more than 0.01 below A's 0.8882

## Tables

| table | rows | parse_failure_rate | verified | note |
|---|---|---|---|---|
| A/model s0 | 10000 | 0.0171 | True |  |
| B/model s0 | 10000 | 0.1006 | True |  |
| A/default s0 | 10000 | 0.0070 | True |  |
| B/default s0 | 10000 | 0.0361 | True |  |
| A/model s1 | 10000 | 0.0166 | True |  |
| B/model s1 | 10000 | 0.0612 | True |  |
| A/default s1 | 10000 | 0.0093 | True |  |
| B/default s1 | 10000 | 0.0177 | True |  |
| A/model s2 | 10000 | 0.0127 | True |  |
| B/model s2 | 10000 | 0.0350 | True |  |
| A/default s2 | 10000 | 0.0036 | True |  |
| B/default s2 | 10000 | 0.0053 | True |  |

## Metrics, target rules

### model setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0475 | 0.0202 | 0.9982 | 0.0000 | 68 |
| A s0 | 0.0480 | 0.0148 | 1.1183 | 0.0000 | 68 |
| B s0 | 0.1326 | 0.1060 | 0.8778 | 0.0357 | 68 |
| floor s1 | 0.0645 | 0.0313 | 0.9750 | 0.0000 | 52 |
| A s1 | 0.0568 | 0.0112 | 1.3135 | 0.0000 | 52 |
| B s1 | 0.1402 | 0.0963 | 0.8857 | 0.0556 | 52 |
| floor s2 | 0.0633 | 0.0413 | 1.0980 | 0.0000 | 35 |
| A s2 | 0.0432 | 0.0230 | 1.0822 | 0.0000 | 35 |
| B s2 | 0.1525 | 0.1255 | 1.0222 | 0.0000 | 35 |

### default setting

| table | wMAE | exaggeration | exception_retention | hardening_rate | n_rules |
|---|---|---|---|---|---|
| floor s0 | 0.0475 | 0.0202 | 0.9982 | 0.0000 | 68 |
| A s0 | 0.1794 | 0.0221 | 1.4138 | 0.0357 | 68 |
| B s0 | 0.1555 | 0.1151 | 0.6324 | 0.2222 | 67 |
| floor s1 | 0.0645 | 0.0313 | 0.9750 | 0.0000 | 52 |
| A s1 | 0.1434 | 0.0135 | 1.2900 | 0.0000 | 52 |
| B s1 | 0.1651 | 0.0792 | 0.9868 | 0.1111 | 52 |
| floor s2 | 0.0633 | 0.0413 | 1.0980 | 0.0000 | 35 |
| A s2 | 0.1795 | 0.0433 | 0.9943 | 0.0000 | 35 |
| B s2 | 0.1932 | 0.0951 | 1.0579 | 0.0000 | 35 |

## Conditions

Not evaluated: a precondition failed (§9.1).

