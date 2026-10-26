# Lever check: adult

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
| 0 | 67 | 7 | 23 | 37 | 0.4624 | 0.0160 | 0.5215 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s0`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.5952 | 0.6778 | 0.0826 | 0.0084 | 0.0742 |
| 0 | {marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9804 | 0.8674 | 0.6980 | -0.1694 | 0.0000 | -0.1694 |
| 0 | {marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.8565 | 0.6979 | -0.1586 | 0.0036 | -0.1622 |
| 0 | {income=>50K} -> {sex=Male} | relationship | 0.8398 | 0.8225 | 0.7078 | -0.1147 | -0.0079 | -0.1068 |
| 0 | {occupation=Transport-moving} -> {sex=Male} | relationship | 0.9107 | 0.9286 | 0.9428 | 0.0142 | -0.0189 | 0.0332 |
| 0 | {hours-per-week=40, marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9814 | 0.8930 | 0.7422 | -0.1508 | 0.0000 | -0.1508 |
| 0 | {hours-per-week=40, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.8837 | 0.7420 | -0.1417 | 0.0046 | -0.1462 |
| 0 | {age=[41,49.2), sex=Male} -> {relationship=Husband} | marital-status | 0.9744 | 0.7756 | 0.8426 | 0.0670 | 0.0061 | 0.0609 |
| 0 | {age=[33,41), sex=Male} -> {relationship=Husband} | marital-status | 0.9868 | 0.6579 | 0.7987 | 0.1408 | 0.0078 | 0.1330 |
| 0 | {age=[41,49.2), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.8768 | 0.6750 | -0.2018 | -0.0002 | -0.2016 |
| 0 | {age=>=49.2, sex=Male} -> {relationship=Husband} | marital-status | 0.9710 | 0.7826 | 0.9051 | 0.1225 | 0.0081 | 0.1144 |
| 0 | {hours-per-week=>=50, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9380 | 0.9675 | 0.0295 | 0.0110 | 0.0185 |
| 0 | {age=>=49.2, marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9583 | 0.9083 | 0.8258 | -0.0826 | 0.0000 | -0.0826 |
| 0 | {age=>=49.2, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9000 | 0.8258 | -0.0742 | 0.0012 | -0.0755 |
| 0 | {occupation=Exec-managerial, sex=Male} -> {relationship=Husband} | marital-status | 0.9800 | 0.7500 | 0.8463 | 0.0963 | 0.0324 | 0.0639 |
| 0 | {age=[41,49.2), income=>50K} -> {relationship=Husband} | sex | 1.0000 | 0.8471 | 0.6838 | -0.1632 | -0.0191 | -0.1441 |
| 0 | {sex=Male, workclass=Self-emp-not-inc} -> {relationship=Husband} | marital-status | 0.9294 | 0.6706 | 0.8333 | 0.1627 | 0.0144 | 0.1484 |
| 0 | {occupation=Prof-specialty, sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.7538 | 0.7368 | -0.0171 | 0.0000 | -0.0171 |
| 0 | {marital-status=Married-civ-spouse, workclass=Self-emp-not-inc} -> {sex=Male} | relationship | 0.9194 | 0.9355 | 1.0000 | 0.0645 | 0.0000 | 0.0645 |
| 0 | {marital-status=Married-civ-spouse, occupation=Sales} -> {relationship=Husband} | sex | 0.9245 | 0.9245 | 0.7382 | -0.1864 | -0.0006 | -0.1858 |
| 0 | {hours-per-week=[30,45), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.8293 | 0.7102 | -0.1191 | -0.0026 | -0.1165 |
| 0 | {hours-per-week=<30, marital-status=Married-civ-spouse} -> {relationship=Wife} | sex | 1.0000 | 0.5366 | 0.8077 | 0.2711 | 0.0428 | 0.2283 |
| 0 | {marital-status=Married-civ-spouse, occupation=Transport-moving} -> {relationship=Husband} | sex | 0.9412 | 0.9412 | 0.9691 | 0.0279 | 0.0000 | 0.0279 |

