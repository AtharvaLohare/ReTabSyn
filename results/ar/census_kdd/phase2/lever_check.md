# Lever check: census_kdd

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
| 0 | 163 | 13 | 33 | 117 | 0.1904 | 0.0128 | 0.7968 | False |
| 1 | 167 | 24 | 23 | 120 | 0.1070 | 0.0319 | 0.8611 | False |
| 2 | 288 | 40 | 50 | 198 | 0.1598 | 0.0423 | 0.7979 | False |

## Inputs

- seed 0: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s0/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s0`
- seed 1: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s1/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s1`
- seed 2: pool `/u/student/2023/es23btech11010/ReTabSyn/runs/census_kdd/phase2/s2/pool/samples.csv`, rules `/u/student/2023/es23btech11010/ReTabSyn/results/ar/census_kdd/rules/s2`

## Rules whose error is mainly the mix

| seed | rule | Z | fixed share | t | pool conf | gap | within | mix |
|---|---|---|---|---|---|---|---|---|
| 0 | {weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9710 | 0.8232 | 0.9157 | 0.0925 | -0.0088 | 0.1013 |
| 0 | {weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9710 | 0.8232 | 0.9168 | 0.0935 | -0.0077 | 0.1013 |
| 0 | {age=>=60.2} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9700 | 0.8100 | 0.9799 | 0.1699 | -0.0080 | 0.1779 |
| 0 | {age=>=60.2} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9700 | 0.8100 | 0.9794 | 0.1694 | -0.0085 | 0.1779 |
| 0 | {full_or_part_time_employment_stat=Not in labor force} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9948 | 0.9635 | 0.9981 | 0.0346 | -0.0009 | 0.0355 |
| 0 | {full_or_part_time_employment_stat=Not in labor force} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9948 | 0.9635 | 0.9962 | 0.0326 | -0.0028 | 0.0355 |
| 0 | {tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9716 | 0.8440 | 0.9325 | 0.0885 | -0.0075 | 0.0960 |
| 0 | {tax_filer_stat=Nonfiler} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9716 | 0.8440 | 0.9319 | 0.0880 | -0.0081 | 0.0960 |
| 0 | {tax_filer_stat=Joint both 65+} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.8116 | 0.8116 | 0.9812 | 0.1696 | -0.0131 | 0.1827 |
| 0 | {tax_filer_stat=Joint both 65+} -> {major_occupation_code=Not in universe} | class_of_worker | 0.8116 | 0.8116 | 0.9817 | 0.1701 | -0.0125 | 0.1827 |
| 0 | {marital_stat=Widowed} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9643 | 0.8571 | 0.9939 | 0.1368 | -0.0025 | 0.1393 |
| 0 | {marital_stat=Widowed} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9643 | 0.8571 | 0.9907 | 0.1335 | -0.0057 | 0.1393 |
| 0 | {detailed_household_summary_in_household=Householder, sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9358 | 0.7156 | 0.7706 | 0.0550 | -0.0102 | 0.0652 |
| 0 | {sex=Female, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9752 | 0.8595 | 0.9289 | 0.0694 | -0.0090 | 0.0784 |
| 0 | {sex=Female, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9752 | 0.8595 | 0.9304 | 0.0709 | -0.0075 | 0.0784 |
| 0 | {marital_stat=Married-civilian spouse present, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9653 | 0.8515 | 0.9295 | 0.0781 | -0.0076 | 0.0856 |
| 0 | {marital_stat=Married-civilian spouse present, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9653 | 0.8515 | 0.9302 | 0.0787 | -0.0070 | 0.0856 |
| 0 | {detailed_household_summary_in_household=Householder, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9583 | 0.8155 | 0.9421 | 0.1266 | -0.0071 | 0.1337 |
| 0 | {detailed_household_summary_in_household=Householder, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9583 | 0.8155 | 0.9429 | 0.1274 | -0.0063 | 0.1337 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, weeks_worked_in_year=[0,26)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9760 | 0.8800 | 0.9235 | 0.0435 | -0.0136 | 0.0571 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, weeks_worked_in_year=[0,26)} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9760 | 0.8800 | 0.9225 | 0.0425 | -0.0146 | 0.0571 |
| 0 | {age=>=60.2, sex=Female} -> {major_occupation_code=Not in universe} | weeks_worked_in_year | 0.9652 | 0.8696 | 0.9940 | 0.1244 | 0.0492 | 0.0752 |
| 0 | {age=>=60.2, sex=Female} -> {major_industry_code=Not in universe or children} | weeks_worked_in_year | 0.9652 | 0.8696 | 0.9948 | 0.1253 | 0.0500 | 0.0752 |
| 0 | {race=White, tax_filer_stat=Nonfiler} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9703 | 0.8416 | 0.9487 | 0.1071 | -0.0088 | 0.1159 |
| 0 | {race=White, tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9703 | 0.8416 | 0.9498 | 0.1083 | -0.0076 | 0.1159 |
| 0 | {sex=Female, tax_filer_stat=Nonfiler} -> {major_occupation_code=Not in universe} | class_of_worker | 0.9775 | 0.9101 | 0.9492 | 0.0391 | -0.0110 | 0.0501 |
| 0 | {sex=Female, tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9775 | 0.9101 | 0.9503 | 0.0401 | -0.0099 | 0.0501 |
| 0 | {income=>50K, marital_stat=Married-civilian spouse present} -> {sex=Male} | detailed_household_summary_in_household | 0.8000 | 0.9143 | 0.9844 | 0.0701 | -0.0019 | 0.0721 |
| 0 | {detailed_household_summary_in_household=Householder, marital_stat=Widowed} -> {major_occupation_code=Not in universe} | weeks_worked_in_year | 0.9524 | 0.8571 | 0.9908 | 0.1336 | 0.0517 | 0.0819 |
| 0 | {detailed_household_summary_in_household=Householder, marital_stat=Widowed} -> {major_industry_code=Not in universe or children} | weeks_worked_in_year | 0.9524 | 0.8571 | 0.9943 | 0.1371 | 0.0552 | 0.0819 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, tax_filer_stat=Joint both 65+} -> {major_occupation_code=Not in universe} | full_or_part_time_employment_stat | 0.9459 | 0.9189 | 0.9958 | 0.0768 | 0.0049 | 0.0719 |
| 0 | {detailed_household_summary_in_household=Spouse of householder, tax_filer_stat=Joint both 65+} -> {major_industry_code=Not in universe or children} | full_or_part_time_employment_stat | 0.9459 | 0.9189 | 0.9958 | 0.0768 | 0.0049 | 0.0719 |
| 0 | {age=<28, race=Black} -> {marital_stat=Never married} | tax_filer_stat | 0.8077 | 0.8846 | 0.9673 | 0.0827 | -0.0063 | 0.0890 |
| 1 | {weeks_worked_in_year=[0,30)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9695 | 0.8295 | 0.7808 | -0.0487 | -0.0000 | -0.0487 |
| 1 | {age=>=62} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9479 | 0.8531 | 0.9135 | 0.0604 | -0.0002 | 0.0606 |
| 1 | {age=>=62} -> {weeks_worked_in_year=[0,30)} | class_of_worker | 0.8531 | 0.8673 | 0.9101 | 0.0428 | -0.0124 | 0.0552 |
| 1 | {tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9630 | 0.8963 | 0.9705 | 0.0742 | 0.0001 | 0.0741 |
| 1 | {marital_stat=Widowed} -> {major_industry_code=Not in universe or children} | major_occupation_code | 0.9872 | 0.8333 | 0.9935 | 0.1602 | -0.0016 | 0.1618 |
| 1 | {marital_stat=Widowed} -> {weeks_worked_in_year=[0,30)} | major_occupation_code | 0.9872 | 0.8333 | 0.9916 | 0.1583 | 0.0114 | 0.1469 |
| 1 | {tax_filer_stat=Joint both 65+} -> {major_industry_code=Not in universe or children} | income | 0.9574 | 0.9149 | 0.9663 | 0.0514 | 0.0158 | 0.0356 |
| 1 | {tax_filer_stat=Joint both 65+} -> {weeks_worked_in_year=[0,30)} | income | 0.9574 | 0.9149 | 0.9694 | 0.0545 | 0.0188 | 0.0356 |
| 1 | {major_industry_code=Construction} -> {sex=Male} | age | 0.9744 | 0.9744 | 0.9994 | 0.0250 | 0.0097 | 0.0153 |
| 1 | {detailed_household_summary_in_household=Householder, sex=Male} -> {marital_stat=Married-civilian spouse present} | tax_filer_stat | 0.9379 | 0.7456 | 0.8951 | 0.1496 | -0.0019 | 0.1514 |
| 1 | {sex=Female, weeks_worked_in_year=[0,30)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9772 | 0.8631 | 0.8030 | -0.0601 | 0.0000 | -0.0601 |
| 1 | {detailed_household_summary_in_household=Householder, weeks_worked_in_year=[0,30)} -> {major_industry_code=Not in universe or children} | class_of_worker | 0.9733 | 0.8824 | 0.9048 | 0.0224 | -0.0009 | 0.0233 |
| 1 | {detailed_household_summary_in_household=Householder, tax_filer_stat=Nonfiler} -> {major_industry_code=Not in universe or children} | full_or_part_time_employment_stat | 0.9403 | 0.9254 | 0.9549 | 0.0295 | 0.0124 | 0.0171 |
| 1 | {age=>=62, detailed_household_summary_in_household=Spouse of householder} -> {weeks_worked_in_year=[0,30)} | class_of_worker | 0.8750 | 0.8929 | 0.9407 | 0.0478 | -0.0020 | 0.0499 |
| 1 | {age=>=62, detailed_household_summary_in_household=Spouse of householder} -> {major_industry_code=Not in universe or children} | weeks_worked_in_year | 0.8929 | 0.8750 | 0.9311 | 0.0561 | 0.0092 | 0.0469 |
| 1 | {income=>50K, marital_stat=Married-civilian spouse present} -> {weeks_worked_in_year=52} | class_of_worker | 0.8148 | 0.8889 | 0.9504 | 0.0615 | 0.0142 | 0.0473 |
| 1 | {age=<28, full_or_part_time_employment_stat=Full-time schedules} -> {marital_stat=Never married} | tax_filer_stat | 1.0000 | 0.7170 | 0.6260 | -0.0910 | 0.0317 | -0.1226 |

(106 such rules in all; the full list is in `lever_check.json`.)

