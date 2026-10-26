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
| 1 | 88 | 7 | 17 | 64 | 0.3826 | 0.0149 | 0.6025 | False |
| 2 | 97 | 13 | 28 | 56 | 0.2489 | 0.0362 | 0.7149 | False |

## Inputs

- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 1 | {sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.5977 | 0.8186 | 0.2209 | 0.0070 | 0.2139 |
| 1 | {marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9846 | 0.9207 | 0.9830 | 0.0623 | -0.0002 | 0.0625 |
| 1 | {marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9097 | 0.9830 | 0.0733 | 0.0117 | 0.0616 |
| 1 | {income=>50K} -> {sex=Male} | relationship | 0.8553 | 0.8377 | 0.9816 | 0.1439 | -0.0007 | 0.1446 |
| 1 | {income=<=50K, marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9732 | 0.9502 | 0.9788 | 0.0286 | -0.0002 | 0.0288 |
| 1 | {income=<=50K, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9310 | 0.9788 | 0.0477 | 0.0196 | 0.0281 |
| 1 | {hours-per-week=>=50, sex=Male} -> {relationship=Husband} | marital-status | 0.9885 | 0.6839 | 0.8861 | 0.2022 | -0.0005 | 0.2027 |
| 1 | {age=[34,41), sex=Male} -> {relationship=Husband} | marital-status | 0.9671 | 0.7105 | 0.8905 | 0.1799 | 0.0077 | 0.1722 |
| 1 | {age=[41,50), sex=Male} -> {relationship=Husband} | marital-status | 0.9867 | 0.7333 | 0.9510 | 0.2176 | 0.0000 | 0.2176 |
| 1 | {age=>=50, sex=Male} -> {relationship=Husband} | marital-status | 0.9783 | 0.7609 | 0.9372 | 0.1763 | -0.0028 | 0.1791 |
| 1 | {hours-per-week=>=50, marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 1.0000 | 0.9520 | 0.9973 | 0.0453 | -0.0003 | 0.0456 |
| 1 | {hours-per-week=>=50, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9520 | 0.9976 | 0.0456 | 0.0000 | 0.0456 |
| 1 | {education=Bachelors, sex=Male} -> {relationship=Husband} | marital-status | 0.9815 | 0.6389 | 0.9443 | 0.3054 | -0.0001 | 0.3055 |
| 1 | {occupation=Exec-managerial, sex=Male} -> {relationship=Husband} | marital-status | 0.9674 | 0.6957 | 0.9529 | 0.2572 | 0.0000 | 0.2572 |
| 1 | {occupation=Prof-specialty, sex=Male} -> {relationship=Husband} | marital-status | 0.9310 | 0.7126 | 0.8539 | 0.1412 | -0.0001 | 0.1414 |
| 1 | {income=>50K, sex=Female} -> {relationship=Wife} | marital-status | 0.8108 | 0.6757 | 0.7068 | 0.0311 | -0.0088 | 0.0399 |
| 1 | {marital-status=Married-civ-spouse, workclass=Local-gov} -> {relationship=Husband} | sex | 0.9032 | 0.9032 | 1.0000 | 0.0968 | 0.0000 | 0.0968 |
| 2 | {sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9626 | 0.5778 | 0.5586 | -0.0192 | -0.0042 | -0.0150 |
| 2 | {sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.5719 | 0.5588 | -0.0131 | -0.0022 | -0.0109 |
| 2 | {marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9813 | 0.9040 | 0.9089 | 0.0050 | -0.0005 | 0.0054 |
| 2 | {income=>50K} -> {sex=Male} | relationship | 0.8216 | 0.8797 | 0.9631 | 0.0835 | 0.0146 | 0.0688 |
| 2 | {income=>50K} -> {marital-status=Married-civ-spouse} | relationship | 0.9917 | 0.8216 | 0.9442 | 0.1226 | -0.0002 | 0.1228 |
| 2 | {hours-per-week=>=50} -> {relationship=Husband} | marital-status | 0.9541 | 0.5612 | 0.7303 | 0.1690 | 0.0220 | 0.1471 |
| 2 | {age=<26} -> {marital-status=Never-married} | relationship | 0.8984 | 0.8930 | 0.9277 | 0.0347 | -0.0482 | 0.0829 |
| 2 | {hours-per-week=40, marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9667 | 0.9190 | 0.8865 | -0.0325 | -0.0010 | -0.0316 |
| 2 | {hours-per-week=40, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9000 | 0.8873 | -0.0127 | 0.0170 | -0.0297 |
| 2 | {hours-per-week=>=50, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9820 | 0.6587 | 0.7873 | 0.1286 | -0.0002 | 0.1288 |
| 2 | {age=[34,41.4), sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9226 | 0.6710 | 0.6768 | 0.0059 | -0.0038 | 0.0096 |
| 2 | {age=>=51, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 1.0000 | 0.7500 | 0.8347 | 0.0847 | -0.0008 | 0.0855 |
| 2 | {age=>=51, sex=Male} -> {relationship=Husband} | marital-status | 0.9429 | 0.7500 | 0.8352 | 0.0852 | -0.0013 | 0.0864 |
| 2 | {age=[41.4,51), sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9701 | 0.7239 | 0.6628 | -0.0611 | 0.0000 | -0.0611 |
| 2 | {age=[41.4,51), sex=Male} -> {relationship=Husband} | marital-status | 0.9478 | 0.7239 | 0.6628 | -0.0611 | 0.0000 | -0.0611 |
| 2 | {hours-per-week=>=50, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9565 | 0.9873 | 0.0308 | 0.0000 | 0.0308 |
| 2 | {age=[34,41.4), marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9558 | 0.9204 | 0.9474 | 0.0270 | -0.0003 | 0.0273 |
| 2 | {age=[41.4,51), marital-status=Married-civ-spouse} -> {sex=Male} | relationship | 0.9905 | 0.9238 | 0.9360 | 0.0122 | 0.0000 | 0.0122 |
| 2 | {age=[41.4,51), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9238 | 0.9360 | 0.0122 | -0.0006 | 0.0128 |
| 2 | {occupation=Exec-managerial, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9451 | 0.7363 | 0.8059 | 0.0696 | 0.0000 | 0.0696 |
| 2 | {occupation=Exec-managerial, sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.7363 | 0.8059 | 0.0696 | 0.0000 | 0.0696 |
| 2 | {hours-per-week=<30, workclass=Private} -> {marital-status=Never-married} | age | 0.8312 | 0.7143 | 0.8623 | 0.1480 | 0.0103 | 0.1377 |
| 2 | {age=[41.4,51), income=>50K} -> {relationship=Husband} | marital-status | 0.9867 | 0.8133 | 0.9177 | 0.1043 | 0.0116 | 0.0928 |
| 2 | {education=Some-college, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9077 | 0.8751 | -0.0326 | -0.0009 | -0.0317 |
| 2 | {age=<26, education=HS-grad} -> {marital-status=Never-married} | relationship | 0.8750 | 0.8906 | 0.9836 | 0.0930 | 0.0152 | 0.0778 |
| 2 | {marital-status=Married-civ-spouse, workclass=Self-emp-not-inc} -> {relationship=Husband} | sex | 0.9375 | 0.9375 | 1.0000 | 0.0625 | 0.0000 | 0.0625 |
| 2 | {marital-status=Married-civ-spouse, occupation=Sales} -> {relationship=Husband} | sex | 1.0000 | 0.8913 | 0.9410 | 0.0497 | 0.0000 | 0.0497 |
| 2 | {hours-per-week=[45,50), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 0.9091 | 0.9091 | 0.9768 | 0.0677 | -0.0007 | 0.0684 |

