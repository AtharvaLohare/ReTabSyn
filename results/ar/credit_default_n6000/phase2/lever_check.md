# Lever check: credit_default_n6000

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
| 0 | 515 | 16 | 69 | 430 | 0.1087 | 0.0237 | 0.8676 | False |
| 1 | 473 | 16 | 67 | 390 | 0.1130 | 0.0179 | 0.8691 | False |
| 2 | 375 | 33 | 57 | 285 | 0.1293 | 0.0546 | 0.8161 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/credit_default_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/credit_default_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {PAY_5=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8243 | 0.7791 | 0.8959 | 0.1168 | 0.0029 | 0.1139 |
| 0 | {PAY_6=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8324 | 0.7834 | 0.8956 | 0.1122 | 0.0023 | 0.1099 |
| 0 | {PAY_3=Revolving} -> {PAY_4=Revolving} | PAY_5 | 0.8577 | 0.9054 | 0.9924 | 0.0870 | 0.0434 | 0.0437 |
| 0 | {PAY_3=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8825 | 0.8969 | 0.9817 | 0.0848 | 0.0082 | 0.0765 |
| 0 | {PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8051 | 0.5735 | 0.7128 | 0.1393 | 0.0046 | 0.1347 |
| 0 | {PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8622 | 0.8938 | 0.9953 | 0.1015 | 0.0020 | 0.0995 |
| 0 | {PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 1.0000 | 0.8217 | 0.9358 | 0.1140 | -0.0199 | 0.1339 |
| 0 | {PAY_2=No-consumption} -> {PAY_3=No-consumption} | PAY_4 | 0.8721 | 0.8941 | 0.9942 | 0.1001 | -0.0010 | 0.1011 |
| 0 | {PAY_2=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8748 | 0.8308 | 0.9900 | 0.1592 | 0.0254 | 0.1338 |
| 0 | {PAY_0=No-consumption} -> {PAY_2=No-consumption} | PAY_3 | 0.8842 | 0.9173 | 0.9991 | 0.0818 | 0.0019 | 0.0799 |
| 0 | {PAY_0=No-consumption} -> {PAY_3=No-consumption} | PAY_4 | 0.8805 | 0.8566 | 0.9937 | 0.1371 | 0.0147 | 0.1224 |
| 0 | {PAY_0=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8971 | 0.8235 | 0.9910 | 0.1675 | 0.0177 | 0.1498 |
| 0 | {PAY_4=Revolving, default_next_month=no} -> {PAY_2=Revolving} | PAY_0 | 0.8854 | 0.8514 | 0.9523 | 0.1010 | 0.0119 | 0.0891 |
| 0 | {EDUCATION=University, default_next_month=no} -> {PAY_2=Revolving} | PAY_0 | 0.8022 | 0.6387 | 0.8064 | 0.1677 | 0.0094 | 0.1583 |
| 0 | {EDUCATION=University, default_next_month=no} -> {PAY_0=Revolving} | PAY_2 | 0.8165 | 0.6282 | 0.8064 | 0.1782 | 0.0237 | 0.1544 |
| 0 | {LIMIT_BAL=[50000,100000), default_next_month=no} -> {PAY_2=Revolving} | PAY_0 | 0.8327 | 0.7063 | 0.8964 | 0.1901 | 0.0156 | 0.1745 |
| 0 | {LIMIT_BAL=[50000,100000), default_next_month=no} -> {PAY_0=Revolving} | PAY_2 | 0.8587 | 0.6914 | 0.8969 | 0.2054 | 0.0357 | 0.1698 |
| 0 | {LIMIT_BAL=[50000,100000), PAY_4=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8624 | 0.8381 | 0.8979 | 0.0598 | -0.0028 | 0.0626 |
| 0 | {LIMIT_BAL=[50000,100000), PAY_6=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8512 | 0.8074 | 0.8906 | 0.0831 | 0.0013 | 0.0818 |
| 0 | {EDUCATION=University, LIMIT_BAL=[50000,100000)} -> {PAY_2=Revolving} | PAY_0 | 0.8073 | 0.6826 | 0.7892 | 0.1065 | 0.0004 | 0.1061 |
| 0 | {PAY_6=No-consumption, default_next_month=no} -> {PAY_2=No-consumption} | PAY_0 | 0.8340 | 0.5900 | 0.7195 | 0.1294 | 0.0122 | 0.1172 |
| 0 | {AGE=>=43, PAY_5=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8209 | 0.7851 | 0.9153 | 0.1302 | 0.0030 | 0.1272 |
| 0 | {LIMIT_BAL=[100000,180000), PAY_5=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8303 | 0.8105 | 0.9464 | 0.1359 | 0.0084 | 0.1275 |
| 0 | {AGE=>=43, PAY_3=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8915 | 0.9094 | 0.9858 | 0.0765 | 0.0033 | 0.0732 |
| 0 | {AGE=<27, PAY_5=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8167 | 0.7939 | 0.8157 | 0.0218 | -0.0114 | 0.0331 |
| 0 | {AGE=[27,31), PAY_6=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8413 | 0.8151 | 0.9175 | 0.1024 | -0.0017 | 0.1041 |
| 0 | {AGE=<27, PAY_6=Revolving} -> {PAY_2=Revolving} | PAY_0 | 0.8259 | 0.7911 | 0.8128 | 0.0217 | -0.0120 | 0.0337 |
| 0 | {PAY_3=No-consumption, PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 1.0000 | 0.8574 | 0.9365 | 0.0791 | -0.0208 | 0.0999 |
| 0 | {LIMIT_BAL=>=280000, PAY_6=Revolving} -> {PAY_4=Revolving} | PAY_3 | 0.8241 | 0.8690 | 0.9827 | 0.1138 | 0.0374 | 0.0764 |
| 0 | {LIMIT_BAL=>=280000, PAY_6=Revolving} -> {PAY_3=Revolving} | PAY_2 | 0.8207 | 0.8138 | 0.9628 | 0.1490 | 0.0286 | 0.1204 |
| 0 | {LIMIT_BAL=>=280000, PAY_3=Revolving} -> {PAY_4=Revolving} | PAY_5 | 0.8821 | 0.9179 | 0.9951 | 0.0772 | 0.0278 | 0.0494 |
| 0 | {LIMIT_BAL=>=280000, PAY_0=Revolving} -> {PAY_4=Revolving} | PAY_5 | 0.8662 | 0.8872 | 0.9889 | 0.1017 | 0.0399 | 0.0618 |
| 0 | {MARRIAGE=Married, PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8165 | 0.6124 | 0.7493 | 0.1369 | 0.0055 | 0.1314 |
| 0 | {MARRIAGE=Married, PAY_5=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8022 | 0.6581 | 0.7603 | 0.1022 | 0.0019 | 0.1004 |
| 0 | {PAY_0=No-consumption, PAY_6=No-consumption} -> {PAY_3=No-consumption} | PAY_2 | 1.0000 | 0.9579 | 0.9991 | 0.0411 | 0.0191 | 0.0220 |
| 0 | {MARRIAGE=Married, PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8810 | 0.8987 | 0.9929 | 0.0942 | 0.0037 | 0.0905 |
| 0 | {MARRIAGE=Married, PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.9924 | 0.8405 | 0.9470 | 0.1065 | -0.0222 | 0.1287 |
| 0 | {MARRIAGE=Married, PAY_2=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8846 | 0.8571 | 0.9889 | 0.1317 | 0.0183 | 0.1134 |
| 0 | {LIMIT_BAL=>=280000, PAY_5=No-consumption} -> {PAY_4=No-consumption} | PAY_3 | 0.8110 | 0.9003 | 0.9638 | 0.0635 | 0.0293 | 0.0342 |
| 0 | {LIMIT_BAL=>=280000, PAY_5=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8316 | 0.7595 | 0.8281 | 0.0686 | 0.0102 | 0.0584 |
| 0 | {LIMIT_BAL=[180000,280000), PAY_6=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.8090 | 0.6875 | 0.7422 | 0.0547 | -0.0087 | 0.0635 |
| 0 | {EDUCATION=Graduate-school, PAY_0=No-consumption} -> {PAY_3=No-consumption} | PAY_4 | 0.8777 | 0.8777 | 0.9930 | 0.1153 | 0.0096 | 0.1057 |
| 0 | {PAY_2=Delay-2-months, PAY_5=Delay-2-months} -> {PAY_3=Delay-2-months} | PAY_4 | 0.9386 | 0.8448 | 0.9491 | 0.1044 | -0.0071 | 0.1115 |
| 0 | {PAY_3=Delay-2-months, PAY_6=Delay-2-months} -> {PAY_4=Delay-2-months} | PAY_5 | 0.9420 | 0.8080 | 0.9631 | 0.1551 | 0.0119 | 0.1431 |
| 0 | {LIMIT_BAL=>=280000, PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.9176 | 0.9064 | 0.9966 | 0.0902 | 0.0039 | 0.0863 |
| 0 | {LIMIT_BAL=>=280000, PAY_3=No-consumption} -> {PAY_2=No-consumption} | PAY_0 | 0.9888 | 0.8839 | 0.9454 | 0.0615 | -0.0190 | 0.0805 |
| 0 | {PAY_3=No-consumption, SEX=Male} -> {PAY_4=No-consumption} | PAY_6 | 0.8544 | 0.9195 | 1.0000 | 0.0805 | 0.0269 | 0.0536 |
| 0 | {LIMIT_BAL=[180000,280000), PAY_3=No-consumption} -> {PAY_4=No-consumption} | PAY_5 | 0.8352 | 0.9080 | 0.9928 | 0.0847 | -0.0010 | 0.0857 |
| 0 | {PAY_3=No-consumption, SEX=Male} -> {PAY_2=No-consumption} | PAY_0 | 0.9923 | 0.8429 | 0.8710 | 0.0281 | -0.0850 | 0.1130 |
| 0 | {AGE=>=43, PAY_0=Paid-duly} -> {PAY_2=Paid-duly} | PAY_3 | 0.8025 | 0.8436 | 1.0000 | 0.1564 | 0.0438 | 0.1126 |

(193 such rules in all; the full list is in `lever_check.json`.)

