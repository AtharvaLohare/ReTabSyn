# Profile: BRFSS

- card: `BRFSS.yaml`, status **CONFIRMED**, sha256 `7d7c52854852aa34…`
- role: study; target `DIABETE4` (binary)
- source rows: 349,333; pool 270,373; test 67,594 (never read in Part B)
- the profiler decides nothing (protocol §13 G5): every line below is a flag.

## Recommendations and flags

1. dependency `_AGEG5YR` -> `_AGE_G` (share 0.9941, 13 values): consider transaction_exclude
2. dependency `_AGEG5YR` -> `_AGE65YR` (share 1.0000, 13 values): consider transaction_exclude
3. dependency `GENHLTH` -> `_RFHLTH` (share 1.0000, 5 values): consider transaction_exclude
4. dependency `EXERANY2` -> `_TOTINDA` (share 1.0000, 2 values): consider transaction_exclude
5. dependency `_TOTINDA` -> `EXERANY2` (share 1.0000, 2 values): consider transaction_exclude
6. dependency `_SMOKER3` -> `SMOKE100` (share 1.0000, 4 values): consider transaction_exclude
7. dependency `_SMOKER3` -> `_RFSMOK3` (share 1.0000, 4 values): consider transaction_exclude
8. dependency `WEIGHT2` -> `WTKG3` (share 1.0000, 521 values): consider transaction_exclude
9. dependency `HEIGHT3` -> `HTIN4` (share 1.0000, 55 values): consider transaction_exclude
10. dependency `HEIGHT3` -> `HTM4` (share 1.0000, 55 values): consider transaction_exclude
11. dependency `WTKG3` -> `WEIGHT2` (share 1.0000, 520 values): consider transaction_exclude
12. dependency `HTIN4` -> `HEIGHT3` (share 1.0000, 55 values): consider transaction_exclude
13. dependency `HTIN4` -> `HTM4` (share 1.0000, 55 values): consider transaction_exclude
14. dependency `HTM4` -> `HEIGHT3` (share 1.0000, 55 values): consider transaction_exclude
15. dependency `HTM4` -> `HTIN4` (share 1.0000, 55 values): consider transaction_exclude
16. dependency `_BMI5` -> `_BMI5CAT` (share 1.0000, 3523 values): consider transaction_exclude
17. dependency `_BMI5` -> `_RFBMI5` (share 1.0000, 3523 values): consider transaction_exclude
18. dependency `_BMI5CAT` -> `_RFBMI5` (share 1.0000, 4 values): consider transaction_exclude
19. `_AGE65YR` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
20. `EXERANY2` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
21. `_TOTINDA` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
22. `SMOKE100` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
23. `_RFSMOK3` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
24. `HEIGHT3` is determined by the other columns (R2 1.0000): consider transaction_exclude
25. `WTKG3` is determined by the other columns (R2 0.9999): consider transaction_exclude
26. `HTIN4` is determined by the other columns (R2 1.0000): consider transaction_exclude
27. `HTM4` is determined by the other columns (R2 1.0000): consider transaction_exclude
28. `_BMI5CAT` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
29. `_RFBMI5` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
30. `_RFHLTH` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
31. SMOTE (without_text_codes) invents values in `SEXVAR`: 0.233 of SMOTE rows carry a value no training row has, e.g. ['1.8345002253363445', '1.9585026744900937', '1.2956646840428196']; consider text_codes
32. SMOTE (without_text_codes) invents values in `_AGE_G`: 0.713 of SMOTE rows carry a value no training row has, e.g. ['4.639982455760432', '5.9157356338441485', '2.319615586237478']; consider text_codes
33. SMOTE (without_text_codes) invents values in `_AGEG5YR`: 0.901 of SMOTE rows carry a value no training row has, e.g. ['7.279964911520863', '11.662942535376596', '3.319615586237478']; consider text_codes
34. SMOTE (without_text_codes) invents values in `_AGE65YR`: 0.454 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.915735633844149', '1.8345002253363445']; consider text_codes
35. SMOTE (without_text_codes) invents values in `GENHLTH`: 0.701 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '3.084264366155851', '3.6392311724749558']; consider text_codes
36. SMOTE (without_text_codes) invents values in `CVDINFR4`: 0.120 of SMOTE rows carry a value no training row has, e.g. ['1.4646522319383433', '1.658307439506062', '1.7232458680486915']; consider text_codes
37. SMOTE (without_text_codes) invents values in `CVDCRHD4`: 0.136 of SMOTE rows carry a value no training row has, e.g. ['1.4646522319383433', '1.5286566039892757', '1.658307439506062']; consider text_codes
38. SMOTE (without_text_codes) invents values in `CVDSTRK3`: 0.102 of SMOTE rows carry a value no training row has, e.g. ['1.1213029980055342', '1.341692560493938', '1.7232458680486915']; consider text_codes
39. SMOTE (without_text_codes) invents values in `ASTHMA3`: 0.249 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.6803844137625221', '1.7043353159571804']; consider text_codes
40. SMOTE (without_text_codes) invents values in `EXERANY2`: 0.308 of SMOTE rows carry a value no training row has, e.g. ['1.3196155862374779', '1.1964869669562113', '1.7043353159571804']; consider text_codes
41. SMOTE (without_text_codes) invents values in `_TOTINDA`: 0.308 of SMOTE rows carry a value no training row has, e.g. ['1.3196155862374779', '1.1964869669562113', '1.7043353159571804']; consider text_codes
42. SMOTE (without_text_codes) invents values in `SMOKE100`: 0.469 of SMOTE rows carry a value no training row has, e.g. ['1.8345002253363445', '1.8035130330437887', '1.5646036766002487']; consider text_codes
43. SMOTE (without_text_codes) invents values in `_SMOKER3`: 0.530 of SMOTE rows carry a value no training row has, e.g. ['3.8345002253363445', '3.8035130330437887', '3.1292073532004974']; consider text_codes
44. SMOTE (without_text_codes) invents values in `_RFSMOK3`: 0.173 of SMOTE rows carry a value no training row has, e.g. ['1.4353963233997513', '1.06983479713745', '1.4806873073576967']; consider text_codes
45. SMOTE (without_text_codes) invents values in `_BMI5CAT`: 0.084 of SMOTE rows carry a value no training row has, e.g. ['2.9585026744900937', '2.0854030301627215', '2.860798936915495']; consider text_codes
46. SMOTE (without_text_codes) invents values in `_RFBMI5`: 0.036 of SMOTE rows carry a value no training row has, e.g. ['1.9585026744900937', '1.0854030301627215', '1.860798936915495']; consider text_codes
47. SMOTE (without_text_codes) invents values in `_RFHLTH`: 0.283 of SMOTE rows carry a value no training row has, e.g. ['1.084264366155851', '1.3196155862374779', '1.5353477680616567']; consider text_codes

## Part A: the whole source file, one column at a time

| column | dtype | distinct | missing | top values (share) | min | 5 largest |
|---|---|---|---|---|---|---|
| `SEXVAR` | float64 | 2 | 0 (0.0000) | 2.0 0.506; 1.0 0.494 | 1.0 | 2.0, 1.0 |
| `_AGE_G` | float64 | 6 | 0 (0.0000) | 6.0 0.429; 4.0 0.153; 3.0 0.144; 2.0 0.115; 5.0 0.089 | 1.0 | 6.0, 5.0, 4.0, 3.0, 2.0 |
| `_AGEG5YR` | float64 | 13 | 0 (0.0000) | 10.0 0.119; 11.0 0.112; 13.0 0.103; 12.0 0.092; 8.0 0.087 | 1.0 | 14.0, 13.0, 12.0, 11.0, 10.0 |
| `_AGE65YR` | float64 | 3 | 0 (0.0000) | 1.0 0.563; 2.0 0.427; 3.0 0.011 | 1.0 | 3.0, 2.0, 1.0 |
| `GENHLTH` | float64 | 5 | 0 (0.0000) | 3.0 0.339; 2.0 0.329; 4.0 0.144; 1.0 0.141; 5.0 0.046 | 1.0 | 5.0, 4.0, 3.0, 2.0, 1.0 |
| `PHYSHLTH` | float64 | 31 | 0 (0.0000) | 88.0 0.588; 30.0 0.078; 2.0 0.064; 1.0 0.042; 3.0 0.038 | 1.0 | 88.0, 77.0, 30.0, 29.0, 28.0 |
| `MENTHLTH` | float64 | 31 | 0 (0.0000) | 88.0 0.581; 30.0 0.060; 2.0 0.057; 5.0 0.049; 10.0 0.038 | 1.0 | 88.0, 77.0, 30.0, 29.0, 28.0 |
| `CVDINFR4` | float64 | 3 | 0 (0.0000) | 2.0 0.936; 1.0 0.058; 7.0 0.005 | 1.0 | 7.0, 2.0, 1.0 |
| `CVDCRHD4` | float64 | 3 | 0 (0.0000) | 2.0 0.927; 1.0 0.064; 7.0 0.009 | 1.0 | 7.0, 2.0, 1.0 |
| `CVDSTRK3` | float64 | 3 | 0 (0.0000) | 2.0 0.953; 1.0 0.045; 7.0 0.002 | 1.0 | 7.0, 2.0, 1.0 |
| `ASTHMA3` | float64 | 3 | 0 (0.0000) | 2.0 0.836; 1.0 0.160; 7.0 0.003 | 1.0 | 7.0, 2.0, 1.0 |
| `DIABETE4` | float64 | 5 | 0 (0.0000) | 3.0 0.827; 1.0 0.140; 4.0 0.024; 2.0 0.007; 7.0 0.001 | 1.0 | 7.0, 4.0, 3.0, 2.0, 1.0 |
| `EXERANY2` | float64 | 2 | 0 (0.0000) | 1.0 0.780; 2.0 0.220 | 1.0 | 2.0, 1.0 |
| `_TOTINDA` | float64 | 2 | 0 (0.0000) | 1.0 0.780; 2.0 0.220 | 1.0 | 2.0, 1.0 |
| `SMOKE100` | float64 | 2 | 0 (0.0000) | 2.0 0.605; 1.0 0.395 | 1.0 | 2.0, 1.0 |
| `_SMOKER3` | float64 | 4 | 0 (0.0000) | 4.0 0.605; 3.0 0.287; 1.0 0.076; 2.0 0.032 | 1.0 | 4.0, 3.0, 2.0, 1.0 |
| `_RFSMOK3` | float64 | 2 | 0 (0.0000) | 1.0 0.892; 2.0 0.108 | 1.0 | 2.0, 1.0 |
| `WEIGHT2` | float64 | 547 | 0 (0.0000) | 200.0 0.053; 180.0 0.048; 150.0 0.043; 160.0 0.042; 170.0 0.040 | 50.0 | 9289.0, 9238.0, 9225.0, 9210.0, 9205.0 |
| `HEIGHT3` | float64 | 56 | 0 (0.0000) | 506.0 0.086; 504.0 0.082; 510.0 0.080; 507.0 0.080; 505.0 0.075 | 300.0 | 711.0, 710.0, 709.0, 707.0, 706.0 |
| `WTKG3` | float64 | 546 | 0 (0.0000) | 9072.0 0.053; 8165.0 0.048; 6804.0 0.043; 7257.0 0.042; 7711.0 0.040 | 2268.0 | 29030.0, 28900.0, 28576.0, 28077.0, 27896.0 |
| `HTIN4` | float64 | 56 | 0 (0.0000) | 66.0 0.086; 64.0 0.082; 70.0 0.080; 67.0 0.080; 65.0 0.075 | 36.0 | 95.0, 94.0, 93.0, 91.0, 90.0 |
| `HTM4` | float64 | 56 | 0 (0.0000) | 168.0 0.086; 163.0 0.082; 178.0 0.080; 170.0 0.080; 165.0 0.075 | 91.0 | 241.0, 239.0, 236.0, 231.0, 229.0 |
| `_BMI5` | float64 | 3712 | 0 (0.0000) | 2663.0 0.011; 2441.0 0.008; 2744.0 0.008; 2746.0 0.008; 2712.0 0.008 | 1205.0 | 9984.0, 9765.0, 9656.0, 9652.0, 9602.0 |
| `_BMI5CAT` | float64 | 4 | 0 (0.0000) | 3.0 0.352; 4.0 0.335; 2.0 0.295; 1.0 0.017 | 1.0 | 4.0, 3.0, 2.0, 1.0 |
| `_RFBMI5` | float64 | 2 | 0 (0.0000) | 2.0 0.687; 1.0 0.313 | 1.0 | 2.0, 1.0 |
| `_RFHLTH` | float64 | 2 | 0 (0.0000) | 1.0 0.810; 2.0 0.190 | 1.0 | 2.0, 1.0 |

Target `DIABETE4` in the whole source file: 3.0 288,996, 1.0 48,896, 4.0 8,470, 2.0 2,476, 7.0 495

## Part B: the pool only

### Types (S15 proposal) and top-value shares (S14)

| column | dtype | distinct | proposed | card | top-value share |
|---|---|---|---|---|---|
| `SEXVAR` | object | 2 | categorical | categorical | 0.5009 |
| `_AGE_G` | object | 6 | categorical | categorical | 0.4274 |
| `_AGEG5YR` | object | 13 | categorical | categorical | 0.1205 |
| `_AGE65YR` | object | 3 | categorical | categorical | 0.5641 |
| `GENHLTH` | object | 5 | categorical | categorical | 0.3383 |
| `PHYSHLTH` | int64 | 30 | numeric | numeric | 0.5988 |
| `MENTHLTH` | int64 | 30 | numeric | numeric | 0.5876 |
| `CVDINFR4` | object | 3 | categorical | categorical | 0.9370 |
| `CVDCRHD4` | object | 3 | categorical | categorical | 0.9282 |
| `CVDSTRK3` | object | 3 | categorical | categorical | 0.9537 |
| `ASTHMA3` | object | 3 | categorical | categorical | 0.8367 |
| `EXERANY2` | object | 2 | categorical | categorical | 0.7834 |
| `_TOTINDA` | object | 2 | categorical | categorical | 0.7834 |
| `SMOKE100` | object | 2 | categorical | categorical | 0.6059 |
| `_SMOKER3` | object | 4 | categorical | categorical | 0.6059 |
| `_RFSMOK3` | object | 2 | categorical | categorical | 0.8927 |
| `WEIGHT2` | int64 | 521 | numeric | numeric | 0.0528 |
| `HEIGHT3` | int64 | 55 | numeric | numeric | 0.0860 |
| `WTKG3` | int64 | 520 | numeric | numeric | 0.0528 |
| `HTIN4` | int64 | 55 | numeric | numeric | 0.0860 |
| `HTM4` | int64 | 55 | numeric | numeric | 0.0860 |
| `_BMI5` | int64 | 3523 | numeric | numeric | 0.0107 |
| `_BMI5CAT` | object | 4 | categorical | categorical | 0.3534 |
| `_RFBMI5` | object | 2 | categorical | categorical | 0.6871 |
| `_RFHLTH` | object | 2 | categorical | categorical | 0.8150 |
| `DIABETE4` | object | 2 | categorical | categorical | 0.8605 |

### Single-column dependencies (share ≥ 0.99)

18 flags with a right-hand column that is not near-constant, 0 trivial ones (a near-constant Y is "determined" by almost any X; S14 drops it anyway). The complete list is in `profile.json`.

| X | Y | share | values of X | trivial |
|---|---|---|---|---|
| `_AGEG5YR` | `_AGE_G` | 0.9941 | 13 |  |
| `_AGEG5YR` | `_AGE65YR` | 1.0000 | 13 |  |
| `GENHLTH` | `_RFHLTH` | 1.0000 | 5 |  |
| `EXERANY2` | `_TOTINDA` | 1.0000 | 2 |  |
| `_TOTINDA` | `EXERANY2` | 1.0000 | 2 |  |
| `_SMOKER3` | `SMOKE100` | 1.0000 | 4 |  |
| `_SMOKER3` | `_RFSMOK3` | 1.0000 | 4 |  |
| `WEIGHT2` | `WTKG3` | 1.0000 | 521 |  |
| `HEIGHT3` | `HTIN4` | 1.0000 | 55 |  |
| `HEIGHT3` | `HTM4` | 1.0000 | 55 |  |
| `WTKG3` | `WEIGHT2` | 1.0000 | 520 |  |
| `HTIN4` | `HEIGHT3` | 1.0000 | 55 |  |
| `HTIN4` | `HTM4` | 1.0000 | 55 |  |
| `HTM4` | `HEIGHT3` | 1.0000 | 55 |  |
| `HTM4` | `HTIN4` | 1.0000 | 55 |  |
| `_BMI5` | `_BMI5CAT` | 1.0000 | 3523 |  |
| `_BMI5` | `_RFBMI5` | 1.0000 | 3523 |  |
| `_BMI5CAT` | `_RFBMI5` | 1.0000 | 4 |  |

### Multi-column determination (flag ≥ 0.999)

| column | metric | score | flag |
|---|---|---|---|
| `_AGE65YR` | accuracy | 1.0000 | FLAG |
| `EXERANY2` | accuracy | 1.0000 | FLAG |
| `_TOTINDA` | accuracy | 1.0000 | FLAG |
| `SMOKE100` | accuracy | 1.0000 | FLAG |
| `_RFSMOK3` | accuracy | 1.0000 | FLAG |
| `_RFBMI5` | accuracy | 1.0000 | FLAG |
| `_RFHLTH` | accuracy | 1.0000 | FLAG |
| `HEIGHT3` | R2 | 1.0000 | FLAG |
| `_BMI5CAT` | accuracy | 1.0000 | FLAG |
| `HTM4` | R2 | 1.0000 | FLAG |
| `HTIN4` | R2 | 1.0000 | FLAG |
| `WTKG3` | R2 | 0.9999 | FLAG |
| `_BMI5` | R2 | 0.9983 |  |
| `_AGE_G` | accuracy | 0.9932 |  |
| `_SMOKER3` | accuracy | 0.9595 |  |
| `CVDSTRK3` | accuracy | 0.9355 |  |
| `CVDINFR4` | accuracy | 0.9267 |  |
| `CVDCRHD4` | accuracy | 0.9165 |  |
| `DIABETE4` | accuracy | 0.8261 |  |
| `SEXVAR` | accuracy | 0.8228 |  |
| `ASTHMA3` | accuracy | 0.7691 |  |
| `_AGEG5YR` | accuracy | 0.5020 |  |
| `GENHLTH` | accuracy | 0.4957 |  |
| `PHYSHLTH` | R2 | 0.1810 |  |
| `WEIGHT2` | R2 | 0.0833 |  |
| `MENTHLTH` | R2 | -0.0677 |  |

### Single-column leakage for the target (flag ≥ 0.99)

| column | metric | score | flag |
|---|---|---|---|
| `GENHLTH` | AUROC | 0.699 |  |
| `_AGEG5YR` | AUROC | 0.687 |  |
| `_AGE_G` | AUROC | 0.679 |  |
| `_BMI5` | AUROC | 0.651 |  |
| `_AGE65YR` | AUROC | 0.637 |  |
| `_BMI5CAT` | AUROC | 0.633 |  |
| `WTKG3` | AUROC | 0.624 |  |
| `WEIGHT2` | AUROC | 0.622 |  |
| `_RFHLTH` | AUROC | 0.620 |  |
| `PHYSHLTH` | AUROC | 0.598 |  |
| `EXERANY2` | AUROC | 0.590 |  |
| `_TOTINDA` | AUROC | 0.590 |  |
| `_RFBMI5` | AUROC | 0.588 |  |
| `CVDCRHD4` | AUROC | 0.559 |  |
| `CVDINFR4` | AUROC | 0.553 |  |
| `_SMOKER3` | AUROC | 0.550 |  |
| `SMOKE100` | AUROC | 0.546 |  |
| `MENTHLTH` | AUROC | 0.535 |  |
| `CVDSTRK3` | AUROC | 0.534 |  |
| `ASTHMA3` | AUROC | 0.523 |  |
| `HEIGHT3` | AUROC | 0.517 |  |
| `HTIN4` | AUROC | 0.517 |  |
| `HTM4` | AUROC | 0.517 |  |
| `SEXVAR` | AUROC | 0.514 |  |
| `_RFSMOK3` | AUROC | 0.502 |  |

### SMOTE check (seed 0 training rows, protocol §6 step 1)

**with text codes** — 1000 real + 5000 SMOTE rows; integer columns: `PHYSHLTH`, `MENTHLTH`, `WEIGHT2`, `HEIGHT3`, `WTKG3`, `HTIN4`, `HTM4`, `_BMI5`

| column | share of SMOTE values never seen in the training rows | examples |
|---|---|---|
| `SEXVAR` | 0.0000 |  |
| `_AGE_G` | 0.0000 |  |
| `_AGEG5YR` | 0.0000 |  |
| `_AGE65YR` | 0.0000 |  |
| `GENHLTH` | 0.0000 |  |
| `CVDINFR4` | 0.0000 |  |
| `CVDCRHD4` | 0.0000 |  |
| `CVDSTRK3` | 0.0000 |  |
| `ASTHMA3` | 0.0000 |  |
| `EXERANY2` | 0.0000 |  |
| `_TOTINDA` | 0.0000 |  |
| `SMOKE100` | 0.0000 |  |
| `_SMOKER3` | 0.0000 |  |
| `_RFSMOK3` | 0.0000 |  |
| `_BMI5CAT` | 0.0000 |  |
| `_RFBMI5` | 0.0000 |  |
| `_RFHLTH` | 0.0000 |  |
| `DIABETE4` | 0.0000 |  |

**without text codes** — 1000 real + 5000 SMOTE rows; integer columns: `PHYSHLTH`, `MENTHLTH`, `WEIGHT2`, `HEIGHT3`, `WTKG3`, `HTIN4`, `HTM4`, `_BMI5`

| column | share of SMOTE values never seen in the training rows | examples |
|---|---|---|
| `SEXVAR` | 0.2326 | 1.8345002253363445, 1.9585026744900937, 1.2956646840428196 |
| `_AGE_G` | 0.7134 | 4.639982455760432, 5.9157356338441485, 2.319615586237478 |
| `_AGEG5YR` | 0.9006 | 7.279964911520863, 11.662942535376596, 3.319615586237478 |
| `_AGE65YR` | 0.4536 | 1.659995613940108, 1.915735633844149, 1.8345002253363445 |
| `GENHLTH` | 0.7008 | 1.659995613940108, 3.084264366155851, 3.6392311724749558 |
| `CVDINFR4` | 0.1204 | 1.4646522319383433, 1.658307439506062, 1.7232458680486915 |
| `CVDCRHD4` | 0.1362 | 1.4646522319383433, 1.5286566039892757, 1.658307439506062 |
| `CVDSTRK3` | 0.1024 | 1.1213029980055342, 1.341692560493938, 1.7232458680486915 |
| `ASTHMA3` | 0.2494 | 1.659995613940108, 1.6803844137625221, 1.7043353159571804 |
| `EXERANY2` | 0.3082 | 1.3196155862374779, 1.1964869669562113, 1.7043353159571804 |
| `_TOTINDA` | 0.3082 | 1.3196155862374779, 1.1964869669562113, 1.7043353159571804 |
| `SMOKE100` | 0.4688 | 1.8345002253363445, 1.8035130330437887, 1.5646036766002487 |
| `_SMOKER3` | 0.5304 | 3.8345002253363445, 3.8035130330437887, 3.1292073532004974 |
| `_RFSMOK3` | 0.1726 | 1.4353963233997513, 1.06983479713745, 1.4806873073576967 |
| `_BMI5CAT` | 0.0842 | 2.9585026744900937, 2.0854030301627215, 2.860798936915495 |
| `_RFBMI5` | 0.0360 | 1.9585026744900937, 1.0854030301627215, 1.860798936915495 |
| `_RFHLTH` | 0.2830 | 1.084264366155851, 1.3196155862374779, 1.5353477680616567 |
| `DIABETE4` | 0.0000 |  |

### GPT-2 token counts (S42, S46)

- augmented rows: 6,000
- longest serialized row: 210 tokens (median 209)
- S42 `max_length` = ceil(1.3 × longest) = **273**; GPT-2 context 1024 → fits

