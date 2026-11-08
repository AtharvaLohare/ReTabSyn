# Lever check: credit_default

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
| 0 | 471 | 32 | 63 | 376 | 0.1033 | 0.0427 | 0.8540 | False |
| 1 | 294 | 23 | 45 | 226 | 0.1215 | 0.0470 | 0.8315 | False |
| 2 | 455 | 51 | 84 | 320 | 0.1781 | 0.0513 | 0.7706 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8291 | 0.7897 | 0.8973 | 0.1076 | -0.0008 | 0.1083 |
| 0 | {PAY_5=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.8187 | 0.8964 | 0.9129 | 0.0165 | -0.0009 | 0.0175 |
| 0 | {PAY_6=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8065 | 0.7652 | 0.7978 | 0.0326 | -0.0403 | 0.0729 |
| 0 | {PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8417 | 0.8917 | 0.9427 | 0.0511 | -0.0135 | 0.0646 |
| 0 | {PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.9917 | 0.8417 | 0.9854 | 0.1437 | -0.0026 | 0.1463 |
| 0 | {PAY_2=No-consumption} -> {PAY_3=No-consumption} | PAY_4 | 0.8174 | 0.8783 | 0.9845 | 0.1062 | 0.0270 | 0.0792 |
| 0 | {PAY_0=No-consumption} -> {PAY_2=No-consumption} | PAY_3 | 0.8630 | 0.9178 | 0.9983 | 0.0805 | 0.0023 | 0.0783 |
| 0 | {PAY_0=No-consumption} -> {PAY_3=No-consumption} | PAY_5 | 0.8219 | 0.8630 | 0.9873 | 0.1243 | 0.0618 | 0.0625 |
| 0 | {PAY_0=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9452 | 0.8082 | 0.9371 | 0.1289 | 0.0261 | 0.1028 |
| 0 | {PAY_5=Revolving, default_next_month=no} -> {PAY_2=Revolving} | PAY_0 | 0.8486 | 0.8060 | 0.8807 | 0.0748 | -0.0239 | 0.0987 |
| 0 | {PAY_6=Revolving, default_next_month=no} -> {PAY_3=Revolving} | PAY_2 | 0.8198 | 0.8491 | 0.8960 | 0.0469 | -0.0023 | 0.0492 |
| 0 | {MARRIAGE=Married, PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8481 | 0.8143 | 0.9284 | 0.1140 | -0.0028 | 0.1169 |
| 0 | {EDUCATION=Graduate-school, PAY_4=Revolving} -> {PAY_3=Revolving} | PAY_2 | 0.8172 | 0.8763 | 0.9138 | 0.0374 | -0.0076 | 0.0451 |
| 0 | {EDUCATION=Graduate-school, PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8065 | 0.8172 | 0.8918 | 0.0746 | -0.0066 | 0.0812 |
| 0 | {EDUCATION=Graduate-school, PAY_5=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.8216 | 0.9027 | 0.9140 | 0.0113 | 0.0000 | 0.0112 |
| 0 | {LIMIT_BAL=[50000,100000), default_next_month=no} -> {PAY_0=Revolving} | PAY_2 | 0.9777 | 0.6760 | 0.6713 | -0.0047 | 0.0107 | -0.0154 |
| 0 | {LIMIT_BAL=[50000,100000), PAY_5=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8400 | 0.8114 | 0.8626 | 0.0512 | -0.0328 | 0.0840 |
| 0 | {EDUCATION=Graduate-school, PAY_2=Revolving} -> {PAY_4=Revolving} | PAY_5 | 0.8538 | 0.8889 | 0.9472 | 0.0583 | 0.0274 | 0.0310 |
| 0 | {LIMIT_BAL=[50000,100000), PAY_3=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8963 | 0.9390 | 0.9847 | 0.0457 | -0.0009 | 0.0465 |
| 0 | {AGE=>=44, PAY_4=Revolving} -> {PAY_0=Revolving} | PAY_2 | 0.8943 | 0.8049 | 0.9332 | 0.1283 | 0.0055 | 0.1228 |
| 0 | {AGE=>=44, PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8862 | 0.8049 | 0.9441 | 0.1392 | 0.0177 | 0.1215 |
| 0 | {AGE=[31,37), PAY_4=Revolving} -> {PAY_3=Revolving} | PAY_2 | 0.8115 | 0.8934 | 0.9257 | 0.0322 | -0.0235 | 0.0557 |
| 0 | {AGE=>=44, PAY_6=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.8264 | 0.8430 | 0.8516 | 0.0087 | -0.0011 | 0.0098 |
| 0 | {LIMIT_BAL=[100000,180000), PAY_5=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.8067 | 0.9076 | 0.9087 | 0.0011 | -0.0159 | 0.0171 |
| 0 | {LIMIT_BAL=>=260000, PAY_4=Revolving} -> {PAY_3=Revolving} | PAY_2 | 0.8205 | 0.8889 | 0.9339 | 0.0450 | -0.0170 | 0.0619 |
| 0 | {LIMIT_BAL=>=260000, PAY_5=Revolving} -> {PAY_4=Revolving} | PAY_6 | 0.8879 | 0.9310 | 0.9412 | 0.0102 | -0.0006 | 0.0107 |
| 0 | {PAY_0=Paid-duly, PAY_4=Paid-duly} -> {PAY_2=Paid-duly} | PAY_3 | 0.8505 | 0.9346 | 0.9650 | 0.0304 | 0.0145 | 0.0158 |
| 0 | {LIMIT_BAL=>=260000, PAY_2=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.9615 | 0.9231 | 0.9417 | 0.0186 | 0.0048 | 0.0138 |
| 0 | {PAY_0=Paid-duly, PAY_6=Paid-duly} -> {PAY_2=Paid-duly} | PAY_3 | 0.8866 | 0.9381 | 0.9507 | 0.0125 | -0.0236 | 0.0362 |
| 0 | {PAY_3=No-consumption, PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.9479 | 0.8750 | 0.9903 | 0.1153 | -0.0026 | 0.1179 |
| 0 | {LIMIT_BAL=[180000,260000), PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8280 | 0.8280 | 0.8595 | 0.0316 | -0.0394 | 0.0709 |
| 0 | {EDUCATION=High-school, PAY_4=Revolving} -> {PAY_0=Revolving} | PAY_2 | 0.8778 | 0.7778 | 0.9080 | 0.1302 | -0.0038 | 0.1340 |
| 0 | {PAY_3=Delay-2-months, PAY_4=Delay-2-months} -> {PAY_2=Delay-2-months} | PAY_0 | 0.8676 | 0.8088 | 0.7033 | -0.1055 | -0.0208 | -0.0847 |
| 0 | {MARRIAGE=Married, PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9194 | 0.9355 | 0.9565 | 0.0211 | -0.0012 | 0.0223 |
| 0 | {MARRIAGE=Married, PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.9194 | 0.8226 | 0.9931 | 0.1705 | -0.0028 | 0.1733 |
| 0 | {EDUCATION=Graduate-school, PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_2 | 0.9508 | 0.9508 | 0.9591 | 0.0083 | -0.0035 | 0.0117 |
| 0 | {MARRIAGE=Married, PAY_2=No-consumption} -> {PAY_4=No-consumption} | PAY_3 | 1.0000 | 0.8621 | 0.9448 | 0.0827 | -0.0241 | 0.1068 |
| 0 | {PAY_2=Delay-2-months, PAY_5=Delay-2-months} -> {PAY_3=Delay-2-months} | PAY_4 | 0.8511 | 0.8936 | 0.9804 | 0.0868 | 0.0301 | 0.0567 |
| 0 | {LIMIT_BAL=>=260000, PAY_6=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9362 | 0.8936 | 0.9551 | 0.0615 | 0.0171 | 0.0443 |
| 0 | {LIMIT_BAL=>=260000, PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8667 | 0.8667 | 0.9849 | 0.1183 | -0.0013 | 0.1196 |
| 0 | {MARRIAGE=Married, PAY_0=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9535 | 0.8372 | 0.9533 | 0.1161 | 0.0086 | 0.1076 |
| 0 | {PAY_0=Delay-1-month, PAY_4=No-consumption} -> {PAY_3=No-consumption} | PAY_2 | 1.0000 | 0.8780 | 0.9929 | 0.1149 | -0.0007 | 0.1156 |
| 0 | {PAY_0=Delay-1-month, PAY_4=No-consumption} -> {PAY_2=No-consumption} | PAY_3 | 1.0000 | 0.8780 | 0.9859 | 0.1078 | -0.0086 | 0.1164 |
| 0 | {AGE=[31,37), PAY_5=No-consumption} -> {PAY_4=No-consumption} | PAY_3 | 0.8205 | 0.8718 | 0.9412 | 0.0694 | -0.0210 | 0.0904 |
| 0 | {PAY_0=Delay-2-months, PAY_4=Delay-2-months} -> {PAY_3=Delay-2-months} | PAY_2 | 0.8421 | 0.8421 | 0.9781 | 0.1360 | 0.0183 | 0.1177 |
| 0 | {PAY_0=Delay-2-months, PAY_4=Delay-2-months} -> {PAY_2=Delay-2-months} | PAY_3 | 0.8421 | 0.8421 | 0.9398 | 0.0977 | -0.0243 | 0.1221 |
| 0 | {EDUCATION=Graduate-school, PAY_0=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8649 | 0.8378 | 0.9567 | 0.1188 | 0.0387 | 0.0802 |
| 0 | {PAY_0=Delay-1-month, PAY_6=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9394 | 0.9394 | 0.9751 | 0.0357 | -0.0150 | 0.0507 |
| 0 | {PAY_0=Delay-1-month, PAY_6=No-consumption} -> {PAY_3=No-consumption} | PAY_2 | 1.0000 | 0.8182 | 0.9684 | 0.1502 | -0.0127 | 0.1629 |
| 0 | {PAY_0=Delay-1-month, PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_3 | 0.9697 | 0.8182 | 0.9608 | 0.1426 | -0.0210 | 0.1635 |

(192 such rules in all; the full list is in `lever_check.json`.)

