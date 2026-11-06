# Lever check: acs_income

**No escalation**

Protocol §10.1. Z is found on the **training rows only**; the gap is decomposed on
B's model-setting pool. The weights are the rules' training-side region shares, and
the truth is the 1,000-row target t_k: the test split is not read here.

A rule is `mix` when the mix term is larger in absolute value than the within-stratum
term. If `mix` rules carry more than 50% of the weighted gap, pairs on the consequent
column cannot fix the rule and the method has to be adapted with the user
(`research_spec.md` §6.1).

## Per seed

| seed | target rules | within | mix | no Z | mix share of gap | within share | no-Z share | escalate |
|---|---|---|---|---|---|---|---|---|
| 0 | 34 | 0 | 0 | 34 | 0.0000 | 0.0000 | 1.0000 | False |
| 1 | 20 | 0 | 0 | 20 | 0.0000 | 0.0000 | 1.0000 | False |
| 2 | 21 | 5 | 0 | 16 | 0.0000 | 0.0341 | 0.9659 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income/rules/s2`

## Rules whose error is mainly the mix

(no rows)

