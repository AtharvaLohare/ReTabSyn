# Lever check: adult_n6000

**ESCALATE: stop and ask the user**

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
| 0 | 151 | 12 | 61 | 78 | 0.5410 | 0.0144 | 0.4446 | True |
| 1 | 89 | 6 | 25 | 58 | 0.1989 | 0.0127 | 0.7884 | False |
| 2 | 229 | 17 | 79 | 133 | 0.3813 | 0.0161 | 0.6026 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/adult_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/adult_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9717 | 0.6267 | 0.7951 | 0.1684 | -0.0022 | 0.1706 |
| 0 | {sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.6201 | 0.7950 | 0.1749 | 0.0080 | 0.1669 |
| 0 | {marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.8902 | 0.7932 | -0.0971 | 0.0075 | -0.1045 |
| 0 | {income=>50K} -> {marital-status=Married-civ-spouse} | relationship | 0.9831 | 0.8705 | 0.9172 | 0.0466 | 0.0016 | 0.0450 |
| 0 | {age=>=50} -> {marital-status=Married-civ-spouse} | relationship | 0.9762 | 0.6312 | 0.5905 | -0.0408 | 0.0003 | -0.0411 |
| 0 | {age=[41,50)} -> {marital-status=Married-civ-spouse} | relationship | 0.9839 | 0.6113 | 0.5850 | -0.0263 | -0.0006 | -0.0257 |
| 0 | {hours-per-week=>=50} -> {marital-status=Married-civ-spouse} | relationship | 0.9836 | 0.6287 | 0.7298 | 0.1011 | -0.0007 | 0.1018 |
| 0 | {occupation=Exec-managerial} -> {marital-status=Married-civ-spouse} | relationship | 0.9372 | 0.6055 | 0.5973 | -0.0082 | 0.0012 | -0.0094 |
| 0 | {occupation=Craft-repair} -> {marital-status=Married-civ-spouse} | relationship | 0.9719 | 0.6368 | 0.7853 | 0.1485 | -0.0037 | 0.1522 |
| 0 | {occupation=Craft-repair} -> {relationship=Husband} | marital-status | 1.0000 | 0.6176 | 0.7847 | 0.1671 | 0.0226 | 0.1445 |
| 0 | {workclass=Self-emp-not-inc} -> {marital-status=Married-civ-spouse} | relationship | 0.9822 | 0.6733 | 0.8722 | 0.1990 | 0.0002 | 0.1987 |
| 0 | {occupation=Transport-moving} -> {marital-status=Married-civ-spouse} | relationship | 0.9553 | 0.6358 | 0.8020 | 0.1662 | -0.0031 | 0.1693 |
| 0 | {occupation=Transport-moving} -> {relationship=Husband} | marital-status | 0.9649 | 0.6198 | 0.8020 | 0.1822 | 0.0201 | 0.1620 |
| 0 | {workclass=Self-emp-inc} -> {marital-status=Married-civ-spouse} | relationship | 0.9954 | 0.7465 | 1.0000 | 0.2535 | 0.0000 | 0.2535 |
| 0 | {workclass=Self-emp-inc} -> {relationship=Husband} | marital-status | 0.9908 | 0.7235 | 1.0000 | 0.2765 | 0.0309 | 0.2456 |
| 0 | {age=[41,50), sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9673 | 0.7647 | 0.8567 | 0.0920 | -0.0007 | 0.0927 |
| 0 | {age=[41,50), sex=Male} -> {relationship=Husband} | marital-status | 0.9967 | 0.7603 | 0.8573 | 0.0970 | 0.0050 | 0.0919 |
| 0 | {age=>=50, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9921 | 0.8324 | 0.8617 | 0.0294 | -0.0017 | 0.0311 |
| 0 | {age=>=50, sex=Male} -> {relationship=Husband} | marital-status | 1.0000 | 0.8301 | 0.8623 | 0.0321 | 0.0024 | 0.0297 |
| 0 | {age=>=50, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9271 | 0.8801 | -0.0470 | 0.0019 | -0.0489 |
| 0 | {age=[34,41), sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9836 | 0.6965 | 0.8504 | 0.1540 | -0.0001 | 0.1541 |
| 0 | {age=[34,41), sex=Male} -> {relationship=Husband} | marital-status | 0.9975 | 0.6902 | 0.8504 | 0.1602 | 0.0075 | 0.1528 |
| 0 | {hours-per-week=>=50, marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9478 | 0.9161 | -0.0317 | 0.0047 | -0.0364 |
| 0 | {age=[41,50), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9208 | 0.8420 | -0.0789 | 0.0045 | -0.0834 |
| 0 | {education=Bachelors, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9875 | 0.6693 | 0.9631 | 0.2939 | -0.0001 | 0.2940 |
| 0 | {education=Bachelors, sex=Male} -> {relationship=Husband} | marital-status | 0.9891 | 0.6661 | 0.9631 | 0.2970 | 0.0045 | 0.2925 |
| 0 | {hours-per-week=40, income=>50K} -> {marital-status=Married-civ-spouse} | relationship | 0.9844 | 0.9029 | 0.9439 | 0.0409 | -0.0004 | 0.0413 |
| 0 | {occupation=Exec-managerial, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9514 | 0.7604 | 0.9731 | 0.2127 | -0.0000 | 0.2128 |
| 0 | {occupation=Exec-managerial, sex=Male} -> {relationship=Husband} | marital-status | 0.9931 | 0.7517 | 0.9731 | 0.2214 | 0.0111 | 0.2103 |
| 0 | {occupation=Prof-specialty, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9920 | 0.7143 | 0.9396 | 0.2253 | -0.0005 | 0.2258 |
| 0 | {occupation=Prof-specialty, sex=Male} -> {relationship=Husband} | marital-status | 0.9920 | 0.7103 | 0.9401 | 0.2299 | 0.0054 | 0.2244 |
| 0 | {hours-per-week=[45,50), sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9847 | 0.6854 | 0.8961 | 0.2107 | 0.0000 | 0.2107 |
| 0 | {age=<26, hours-per-week=<30} -> {marital-status=Never-married} | relationship | 0.9798 | 0.9422 | 0.8174 | -0.1248 | 0.0167 | -0.1415 |
| 0 | {marital-status=Married-civ-spouse, workclass=Self-emp-not-inc} -> {relationship=Husband} | sex | 1.0000 | 0.9118 | 0.9936 | 0.0819 | 0.0064 | 0.0755 |
| 0 | {age=[41,50), hours-per-week=>=50} -> {marital-status=Married-civ-spouse} | relationship | 0.9822 | 0.7160 | 0.7023 | -0.0137 | -0.0008 | -0.0129 |
| 0 | {marital-status=Married-civ-spouse, occupation=Sales} -> {relationship=Husband} | sex | 1.0000 | 0.9211 | 0.9396 | 0.0185 | 0.0000 | 0.0185 |
| 0 | {education=HS-grad, income=>50K} -> {marital-status=Married-civ-spouse} | relationship | 0.9698 | 0.9195 | 0.9614 | 0.0420 | 0.0000 | 0.0420 |
| 0 | {hours-per-week=[45,50), marital-status=Married-civ-spouse} -> {relationship=Husband} | sex | 1.0000 | 0.9435 | 0.9155 | -0.0280 | 0.0026 | -0.0306 |
| 0 | {hours-per-week=>=50, occupation=Exec-managerial} -> {marital-status=Married-civ-spouse} | relationship | 0.9713 | 0.6703 | 0.6915 | 0.0212 | -0.0004 | 0.0216 |
| 0 | {age=[34,41), hours-per-week=>=50} -> {marital-status=Married-civ-spouse} | relationship | 0.9891 | 0.6496 | 0.7795 | 0.1298 | 0.0000 | 0.1298 |
| 0 | {age=[34,41), hours-per-week=>=50} -> {relationship=Husband} | marital-status | 0.9891 | 0.6241 | 0.7069 | 0.0829 | -0.0419 | 0.1247 |
| 0 | {education=Some-college, income=>50K} -> {marital-status=Married-civ-spouse} | relationship | 0.9741 | 0.9185 | 0.9841 | 0.0656 | 0.0000 | 0.0656 |
| 0 | {sex=Male, workclass=Local-gov} -> {marital-status=Married-civ-spouse} | relationship | 0.9812 | 0.6692 | 0.8387 | 0.1695 | 0.0000 | 0.1695 |
| 0 | {sex=Male, workclass=Local-gov} -> {relationship=Husband} | marital-status | 0.9774 | 0.6617 | 0.8387 | 0.1771 | 0.0094 | 0.1676 |
| 0 | {education=Masters, sex=Male} -> {marital-status=Married-civ-spouse} | relationship | 0.9759 | 0.7189 | 0.9140 | 0.1951 | 0.0000 | 0.1951 |
| 0 | {education=Masters, sex=Male} -> {relationship=Husband} | marital-status | 0.9960 | 0.7108 | 0.9140 | 0.2031 | 0.0102 | 0.1929 |
| 0 | {age=>=50, hours-per-week=>=50} -> {marital-status=Married-civ-spouse} | relationship | 0.9879 | 0.7540 | 0.7346 | -0.0194 | 0.0000 | -0.0194 |
| 0 | {age=>=50, hours-per-week=>=50} -> {relationship=Husband} | marital-status | 0.9919 | 0.7258 | 0.6950 | -0.0308 | -0.0121 | -0.0187 |
| 0 | {age=[41,50), occupation=Exec-managerial} -> {marital-status=Married-civ-spouse} | relationship | 0.9713 | 0.6967 | 0.6217 | -0.0750 | 0.0000 | -0.0750 |
| 0 | {age=<26, occupation=Adm-clerical} -> {marital-status=Never-married} | relationship | 0.8850 | 0.8800 | 0.6147 | -0.2653 | 0.0236 | -0.2889 |

(165 such rules in all; the full list is in `lever_check.json`.)

