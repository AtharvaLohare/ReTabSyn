# Lever check: bank_n6000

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
| 0 | 285 | 25 | 2 | 258 | 0.0013 | 0.0196 | 0.9790 | False |
| 1 | 244 | 2 | 1 | 241 | 0.0008 | 0.0012 | 0.9980 | False |
| 2 | 258 | 29 | 3 | 226 | 0.0029 | 0.0211 | 0.9760 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {age=[36,42), month=jun} -> {contact=unknown} | y | 0.8945 | 0.9146 | 1.0000 | 0.0854 | 0.0393 | 0.0461 |
| 0 | {education=primary, month=jun} -> {contact=unknown} | y | 0.9286 | 0.9156 | 0.9845 | 0.0689 | 0.0195 | 0.0495 |
| 1 | {contact=unknown, day=>=24} -> {month=may} | housing | 0.8553 | 0.9277 | 0.9643 | 0.0366 | -0.0012 | 0.0378 |
| 2 | {age=[42,51), month=jun} -> {contact=unknown} | pdays | 0.9635 | 0.8958 | 0.9954 | 0.0996 | 0.0498 | 0.0498 |
| 2 | {campaign=>=4, month=jun} -> {contact=unknown} | poutcome | 0.9818 | 0.9273 | 1.0000 | 0.0727 | 0.0257 | 0.0470 |
| 2 | {day=[7,13), month=jun} -> {contact=unknown} | pdays | 0.9669 | 0.9504 | 1.0000 | 0.0496 | 0.0171 | 0.0325 |

