# Lever check: bank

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
| 0 | 88 | 4 | 1 | 83 | 0.0022 | 0.0025 | 0.9953 | False |
| 1 | 77 | 6 | 1 | 70 | 0.0006 | 0.0087 | 0.9908 | False |
| 2 | 85 | 12 | 4 | 69 | 0.0102 | 0.0329 | 0.9569 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/bank/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/bank/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {job=retired} -> {age=>=51} | marital | 0.9200 | 0.9400 | 0.9975 | 0.0575 | 0.0232 | 0.0343 |
| 1 | {day=[7,13), job=management} -> {education=tertiary} | contact | 0.8182 | 0.9394 | 0.9543 | 0.0149 | 0.0008 | 0.0141 |
| 2 | {job=technician, month=aug} -> {housing=no} | loan | 0.8889 | 0.9333 | 0.9553 | 0.0219 | 0.0054 | 0.0165 |
| 2 | {day=[18,25), month=aug} -> {housing=no} | loan | 0.8182 | 0.8788 | 0.9939 | 0.1151 | 0.0345 | 0.0806 |
| 2 | {campaign=>=4, month=jun} -> {contact=unknown} | pdays | 0.9286 | 0.8929 | 0.9044 | 0.0116 | -0.0355 | 0.0471 |
| 2 | {balance=[267.6,666.8), month=jun} -> {contact=unknown} | campaign | 0.8000 | 0.8800 | 0.7597 | -0.1203 | -0.0189 | -0.1015 |

