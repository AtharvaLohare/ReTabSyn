# Lever check: acs_income_n6000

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
| 0 | 86 | 2 | 3 | 81 | 0.0049 | 0.0029 | 0.9922 | False |
| 1 | 59 | 0 | 0 | 59 | 0.0000 | 0.0000 | 1.0000 | False |
| 2 | 92 | 4 | 0 | 88 | 0.0000 | 0.0045 | 0.9955 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/acs_income_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/acs_income_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {RELP=Group-quarters-noninst} -> {MAR=Never-married} | AGEP | 0.8214 | 0.8929 | 0.9221 | 0.0292 | 0.0013 | 0.0279 |
| 0 | {AGEP=<28, RELP=Own-child} -> {MAR=Never-married} | SEX | 1.0000 | 0.9618 | 0.9589 | -0.0029 | 0.0003 | -0.0032 |
| 0 | {AGEP=<28, WKHP=<25} -> {MAR=Never-married} | RELP | 0.8609 | 0.9437 | 0.8460 | -0.0977 | -0.0248 | -0.0729 |

