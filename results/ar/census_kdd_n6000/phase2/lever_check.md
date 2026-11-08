# Lever check: census_kdd_n6000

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
| 0 | 241 | 11 | 66 | 164 | 0.2365 | 0.0117 | 0.7518 | False |
| 1 | 476 | 32 | 66 | 378 | 0.1359 | 0.0128 | 0.8512 | False |
| 2 | 473 | 42 | 107 | 324 | 0.1871 | 0.0290 | 0.7839 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd_n6000/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd_n6000/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 1.0000 | 0.8111 | 0.7768 | -0.0342 | -0.0017 | -0.0325 |
| 0 | {weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 1.0000 | 0.8111 | 0.7746 | -0.0365 | -0.0040 | -0.0325 |
| 0 | {age=>=61} -> {major_occupation_code=Not in universe} | class_of_worker | 1.0000 | 0.8107 | 0.8851 | 0.0744 | -0.0047 | 0.0791 |
| 0 | {age=>=61} -> {major_industry_code=Not in universe or children} | class_of_worker | 1.0000 | 0.8107 | 0.8880 | 0.0773 | -0.0018 | 0.0791 |
| 0 | {age=[37,46)} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9265 | 0.6946 | 0.7563 | 0.0617 | 0.0013 | 0.0604 |
| 0 | {tax_filer_stat=Nonfiler} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9952 | 0.8532 | 0.5586 | -0.2946 | -0.0030 | -0.2916 |
| 0 | {tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9952 | 0.8532 | 0.5598 | -0.2935 | -0.0018 | -0.2916 |
| 0 | {major_occupation_code=Executive admin and managerial} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9925 | 0.6917 | 0.7386 | 0.0469 | 0.0049 | 0.0420 |
| 0 | {income=>50K} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9981 | 0.7557 | 0.8255 | 0.0698 | 0.0003 | 0.0694 |
| 0 | {marital_stat=Widowed} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9767 | 0.8159 | 0.9189 | 0.1030 | -0.0089 | 0.1120 |
| 0 | {marital_stat=Widowed} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9767 | 0.8159 | 0.9256 | 0.1097 | -0.0022 | 0.1120 |
| 0 | {class_of_worker=Self-employed-not incorporated} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9558 | 0.7429 | 0.8148 | 0.0719 | -0.0004 | 0.0723 |
| 0 | {tax_filer_stat=Joint both 65+} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9806 | 0.8615 | 0.9923 | 0.1308 | -0.0031 | 0.1339 |
| 0 | {tax_filer_stat=Joint both 65+} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9806 | 0.8615 | 0.9929 | 0.1314 | -0.0025 | 0.1339 |
| 0 | {education=7th and 8th grade} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9586 | 0.6504 | 0.9556 | 0.3052 | -0.0042 | 0.3094 |
| 0 | {education=7th and 8th grade} -> {major_industry_code=Not in universe or children} | major_occupation_code | 0.9812 | 0.6504 | 0.9556 | 0.3052 | -0.0058 | 0.3110 |
| 0 | {class_of_worker=Self-employed-incorporated} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9380 | 0.8295 | 0.7866 | -0.0429 | -0.0002 | -0.0427 |
| 0 | {detailed_household_summary_in_household=Householder, sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9295 | 0.7317 | 0.8776 | 0.1459 | 0.0013 | 0.1446 |
| 0 | {sex=Female, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9953 | 0.8277 | 0.7636 | -0.0641 | -0.0025 | -0.0616 |
| 0 | {sex=Female, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9953 | 0.8277 | 0.7609 | -0.0668 | -0.0051 | -0.0616 |
| 0 | {marital_stat=Married-civilian spouse present, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9991 | 0.8377 | 0.9024 | 0.0647 | -0.0026 | 0.0672 |
| 0 | {marital_stat=Married-civilian spouse present, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9991 | 0.8377 | 0.9017 | 0.0640 | -0.0032 | 0.0672 |
| 0 | {education=High school graduate, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9888 | 0.8217 | 0.8549 | 0.0332 | -0.0020 | 0.0352 |
| 0 | {education=High school graduate, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9888 | 0.8217 | 0.8524 | 0.0307 | -0.0045 | 0.0352 |
| 0 | {age=[46,61), weeks_worked_in_year=52} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9975 | 0.7363 | 0.7183 | -0.0180 | 0.0007 | -0.0187 |
| 0 | {age=[37,46), weeks_worked_in_year=52} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9961 | 0.7203 | 0.7569 | 0.0367 | 0.0028 | 0.0339 |
| 0 | {age=>=61, sex=Female} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9946 | 0.8527 | 0.9475 | 0.0947 | -0.0025 | 0.0972 |
| 0 | {age=>=61, sex=Female} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9946 | 0.8527 | 0.9434 | 0.0906 | -0.0066 | 0.0972 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9943 | 0.8430 | 0.8735 | 0.0305 | -0.0042 | 0.0347 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9943 | 0.8430 | 0.8742 | 0.0312 | -0.0035 | 0.0347 |
| 0 | {age=[46,61), full_or_part_time_employment_stat=Children or Armed Forces} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9162 | 0.7454 | 0.7417 | -0.0038 | -0.0010 | -0.0028 |
| 0 | {age=[46,61), sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9375 | 0.7730 | 0.8301 | 0.0570 | -0.0014 | 0.0585 |
| 0 | {age=[37,46), sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9403 | 0.7233 | 0.8449 | 0.1216 | -0.0007 | 0.1222 |
| 0 | {age=<28, sex=Male} -> {marital_stat=Never married} | tax_filer_stat | 0.9634 | 0.7770 | 0.8857 | 0.1087 | 0.0323 | 0.0764 |
| 0 | {age=>=61, education=High school graduate} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9765 | 0.8230 | 0.9066 | 0.0836 | -0.0017 | 0.0853 |
| 0 | {age=>=61, education=High school graduate} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9765 | 0.8230 | 0.9036 | 0.0806 | -0.0047 | 0.0853 |
| 0 | {age=[46,61), education=High school graduate} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9389 | 0.7249 | 0.7255 | 0.0006 | -0.0052 | 0.0059 |
| 0 | {age=[37,46), full_or_part_time_employment_stat=Full-time schedules} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9881 | 0.7292 | 0.7273 | -0.0019 | 0.0004 | -0.0023 |
| 0 | {income=>50K, sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9976 | 0.8129 | 0.8544 | 0.0415 | 0.0003 | 0.0412 |
| 0 | {major_occupation_code=Professional specialty, weeks_worked_in_year=52} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9951 | 0.7226 | 0.7027 | -0.0199 | 0.0000 | -0.0199 |
| 0 | {age=>=61, detailed_household_summary_in_household=Spouse of householder} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9831 | 0.8310 | 0.9174 | 0.0864 | -0.0030 | 0.0894 |
| 0 | {age=>=61, detailed_household_summary_in_household=Spouse of householder} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9831 | 0.8310 | 0.9174 | 0.0864 | -0.0030 | 0.0894 |
| 0 | {major_occupation_code=Precision production craft & repair, weeks_worked_in_year=52} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9845 | 0.7422 | 0.7824 | 0.0401 | 0.0001 | 0.0400 |
| 0 | {detailed_household_summary_in_household=Householder, major_occupation_code=Precision production craft & repair} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9718 | 0.7367 | 0.8473 | 0.1106 | 0.0001 | 0.1105 |
| 0 | {class_of_worker=Private, income=>50K} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9871 | 0.7588 | 0.7986 | 0.0398 | 0.0004 | 0.0393 |
| 0 | {major_occupation_code=Executive admin and managerial, sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9899 | 0.7441 | 0.8217 | 0.0776 | 0.0006 | 0.0770 |
| 0 | {full_or_part_time_employment_stat=Children or Armed Forces, major_occupation_code=Executive admin and managerial} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9820 | 0.7302 | 0.7658 | 0.0356 | 0.0014 | 0.0343 |
| 0 | {class_of_worker=Self-employed-not incorporated, weeks_worked_in_year=52} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9508 | 0.7803 | 0.8165 | 0.0362 | -0.0001 | 0.0363 |
| 0 | {citizenship=Foreign born- Not a citizen of U S, sex=Female} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9590 | 0.5615 | 0.2937 | -0.2678 | 0.0013 | -0.2690 |
| 0 | {citizenship=Foreign born- Not a citizen of U S, sex=Female} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9590 | 0.5615 | 0.2937 | -0.2678 | 0.0013 | -0.2690 |

(239 such rules in all; the full list is in `lever_check.json`.)

