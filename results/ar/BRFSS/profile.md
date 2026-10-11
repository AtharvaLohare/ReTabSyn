# Profile: BRFSS

- card: `BRFSS.yaml`, status **DRAFT**, sha256 `370e41a65b017d10…`
- role: study; target `DIABETE4` (binary)
- source rows: 349,333; pool 277,089; test 69,273 (never read in Part B)
- the profiler decides nothing (protocol §13 G5): every line below is a flag.

## Recommendations and flags

1. dependency `_AGEG5YR` -> `_AGE_G` (share 0.9943, 13 values): consider transaction_exclude
2. dependency `_AGEG5YR` -> `_AGE65YR` (share 1.0000, 13 values): consider transaction_exclude
3. dependency `GENHLTH` -> `_RFHLTH` (share 1.0000, 5 values): consider transaction_exclude
4. dependency `EXERANY2` -> `_TOTINDA` (share 1.0000, 2 values): consider transaction_exclude
5. dependency `_TOTINDA` -> `EXERANY2` (share 1.0000, 2 values): consider transaction_exclude
6. dependency `_SMOKER3` -> `SMOKE100` (share 1.0000, 4 values): consider transaction_exclude
7. dependency `_SMOKER3` -> `_RFSMOK3` (share 1.0000, 4 values): consider transaction_exclude
8. dependency `WEIGHT2` -> `WTKG3` (share 1.0000, 522 values): consider transaction_exclude
9. dependency `HEIGHT3` -> `HTIN4` (share 1.0000, 54 values): consider transaction_exclude
10. dependency `HEIGHT3` -> `HTM4` (share 1.0000, 54 values): consider transaction_exclude
11. dependency `WTKG3` -> `WEIGHT2` (share 0.9999, 521 values): consider transaction_exclude
12. dependency `HTIN4` -> `HEIGHT3` (share 1.0000, 54 values): consider transaction_exclude
13. dependency `HTIN4` -> `HTM4` (share 1.0000, 54 values): consider transaction_exclude
14. dependency `HTM4` -> `HEIGHT3` (share 1.0000, 54 values): consider transaction_exclude
15. dependency `HTM4` -> `HTIN4` (share 1.0000, 54 values): consider transaction_exclude
16. dependency `_BMI5` -> `_BMI5CAT` (share 1.0000, 3539 values): consider transaction_exclude
17. dependency `_BMI5` -> `_RFBMI5` (share 1.0000, 3539 values): consider transaction_exclude
18. dependency `_BMI5CAT` -> `_RFBMI5` (share 1.0000, 4 values): consider transaction_exclude
19. `_AGE65YR` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
20. `EXERANY2` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
21. `_TOTINDA` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
22. `SMOKE100` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
23. `_RFSMOK3` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
24. `HEIGHT3` is determined by the other columns (R2 1.0000): consider transaction_exclude
25. `WTKG3` is determined by the other columns (R2 0.9991): consider transaction_exclude
26. `HTIN4` is determined by the other columns (R2 0.9999): consider transaction_exclude
27. `HTM4` is determined by the other columns (R2 1.0000): consider transaction_exclude
28. `_BMI5CAT` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
29. `_RFBMI5` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
30. `_RFHLTH` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
31. SMOTE (without_text_codes) invents values in `SEXVAR`: 0.244 of SMOTE rows carry a value no training row has, e.g. ['1.0414973255099063', '1.440255338666325', '1.93016520286255']; consider text_codes
32. SMOTE (without_text_codes) invents values in `_AGE_G`: 0.714 of SMOTE rows carry a value no training row has, e.g. ['4.29997806970054', '5.823731138046617', '4.639231172474956']; consider text_codes
33. SMOTE (without_text_codes) invents values in `_AGEG5YR`: 0.907 of SMOTE rows carry a value no training row has, e.g. ['6.939960525460971', '11.559327845116542', '8.917693517424867']; consider text_codes
34. SMOTE (without_text_codes) invents values in `_AGE65YR`: 0.461 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.9118655690233086', '1.3196155862374779']; consider text_codes
35. SMOTE (without_text_codes) invents values in `GENHLTH`: 0.723 of SMOTE rows carry a value no training row has, e.g. ['3.319991227880216', '3.319615586237478', '2.330999549327311']; consider text_codes
36. SMOTE (without_text_codes) invents values in `CVDINFR4`: 0.135 of SMOTE rows carry a value no training row has, e.g. ['1.6721160059817415', '1.3821329088259877', '1.0867703137207294']; consider text_codes
37. SMOTE (without_text_codes) invents values in `CVDCRHD4`: 0.137 of SMOTE rows carry a value no training row has, e.g. ['1.0881344309766914', '1.3196155862374779', '4.086569267227086']; consider text_codes
38. SMOTE (without_text_codes) invents values in `CVDSTRK3`: 0.088 of SMOTE rows carry a value no training row has, e.g. ['1.06983479713745', '1.8786970019944658', '1.1745898512471864']; consider text_codes
39. SMOTE (without_text_codes) invents values in `ASTHMA3`: 0.282 of SMOTE rows carry a value no training row has, e.g. ['1.340004386059892', '1.8345002253363445', '1.5353477680616567']; consider text_codes
40. SMOTE (without_text_codes) invents values in `EXERANY2`: 0.345 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.0881344309766914', '1.5353477680616567']; consider text_codes
41. SMOTE (without_text_codes) invents values in `_TOTINDA`: 0.345 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.0881344309766914', '1.5353477680616567']; consider text_codes
42. SMOTE (without_text_codes) invents values in `SMOKE100`: 0.490 of SMOTE rows carry a value no training row has, e.g. ['1.0881344309766914', '1.5353477680616567', '1.8035130330437887']; consider text_codes
43. SMOTE (without_text_codes) invents values in `_SMOKER3`: 0.575 of SMOTE rows carry a value no training row has, e.g. ['3.0881344309766914', '3.0706955361233135', '3.4105390991313667']; consider text_codes
44. SMOTE (without_text_codes) invents values in `_RFSMOK3`: 0.199 of SMOTE rows carry a value no training row has, e.g. ['1.4646522319383433', '1.1964869669562113', '1.4897858679882408']; consider text_codes
45. SMOTE (without_text_codes) invents values in `_BMI5CAT`: 0.081 of SMOTE rows carry a value no training row has, e.g. ['2.4822740000815435', '3.8024440943215216', '3.9150337101105337']; consider text_codes
46. SMOTE (without_text_codes) invents values in `_RFBMI5`: 0.037 of SMOTE rows carry a value no training row has, e.g. ['1.4822740000815435', '1.5768079196382558', '1.4051485536784067']; consider text_codes
47. SMOTE (without_text_codes) invents values in `_RFHLTH`: 0.287 of SMOTE rows carry a value no training row has, e.g. ['1.659995613940108', '1.3196155862374779', '1.1654997746636555']; consider text_codes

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
| `SEXVAR` | object | 2 | categorical | categorical | 0.5030 |
| `_AGE_G` | object | 6 | categorical | categorical | 0.4300 |
| `_AGEG5YR` | object | 13 | categorical | categorical | 0.1198 |
| `_AGE65YR` | object | 3 | categorical | categorical | 0.5615 |
| `GENHLTH` | object | 5 | categorical | categorical | 0.3391 |
| `PHYSHLTH` | int64 | 31 | numeric | numeric | 0.5878 |
| `MENTHLTH` | int64 | 31 | numeric | numeric | 0.5827 |
| `CVDINFR4` | object | 3 | categorical | categorical | 0.9361 |
| `CVDCRHD4` | object | 3 | categorical | categorical | 0.9272 |
| `CVDSTRK3` | object | 3 | categorical | categorical | 0.9525 |
| `ASTHMA3` | object | 3 | categorical | categorical | 0.8372 |
| `EXERANY2` | object | 2 | categorical | categorical | 0.7795 |
| `_TOTINDA` | object | 2 | categorical | categorical | 0.7795 |
| `SMOKE100` | object | 2 | categorical | categorical | 0.6052 |
| `_SMOKER3` | object | 4 | categorical | categorical | 0.6052 |
| `_RFSMOK3` | object | 2 | categorical | categorical | 0.8920 |
| `WEIGHT2` | int64 | 522 | numeric | numeric | 0.0528 |
| `HEIGHT3` | int64 | 54 | numeric | numeric | 0.0867 |
| `WTKG3` | int64 | 521 | numeric | numeric | 0.0528 |
| `HTIN4` | int64 | 54 | numeric | numeric | 0.0867 |
| `HTM4` | int64 | 54 | numeric | numeric | 0.0867 |
| `_BMI5` | int64 | 3539 | numeric | numeric | 0.0108 |
| `_BMI5CAT` | object | 4 | categorical | categorical | 0.3526 |
| `_RFBMI5` | object | 2 | categorical | categorical | 0.6868 |
| `_RFHLTH` | object | 2 | categorical | categorical | 0.8094 |
| `DIABETE4` | object | 2 | categorical | categorical | 0.8584 |

### Single-column dependencies (share ≥ 0.99)

18 flags with a right-hand column that is not near-constant, 0 trivial ones (a near-constant Y is "determined" by almost any X; S14 drops it anyway). The complete list is in `profile.json`.

| X | Y | share | values of X | trivial |
|---|---|---|---|---|
| `_AGEG5YR` | `_AGE_G` | 0.9943 | 13 |  |
| `_AGEG5YR` | `_AGE65YR` | 1.0000 | 13 |  |
| `GENHLTH` | `_RFHLTH` | 1.0000 | 5 |  |
| `EXERANY2` | `_TOTINDA` | 1.0000 | 2 |  |
| `_TOTINDA` | `EXERANY2` | 1.0000 | 2 |  |
| `_SMOKER3` | `SMOKE100` | 1.0000 | 4 |  |
| `_SMOKER3` | `_RFSMOK3` | 1.0000 | 4 |  |
| `WEIGHT2` | `WTKG3` | 1.0000 | 522 |  |
| `HEIGHT3` | `HTIN4` | 1.0000 | 54 |  |
| `HEIGHT3` | `HTM4` | 1.0000 | 54 |  |
| `WTKG3` | `WEIGHT2` | 0.9999 | 521 |  |
| `HTIN4` | `HEIGHT3` | 1.0000 | 54 |  |
| `HTIN4` | `HTM4` | 1.0000 | 54 |  |
| `HTM4` | `HEIGHT3` | 1.0000 | 54 |  |
| `HTM4` | `HTIN4` | 1.0000 | 54 |  |
| `_BMI5` | `_BMI5CAT` | 1.0000 | 3539 |  |
| `_BMI5` | `_RFBMI5` | 1.0000 | 3539 |  |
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
| `HTIN4` | R2 | 0.9999 | FLAG |
| `WTKG3` | R2 | 0.9991 | FLAG |
| `_BMI5` | R2 | 0.9983 |  |
| `_AGE_G` | accuracy | 0.9934 |  |
| `_SMOKER3` | accuracy | 0.9591 |  |
| `CVDSTRK3` | accuracy | 0.9344 |  |
| `CVDINFR4` | accuracy | 0.9254 |  |
| `CVDCRHD4` | accuracy | 0.9141 |  |
| `DIABETE4` | accuracy | 0.8233 |  |
| `SEXVAR` | accuracy | 0.8228 |  |
| `ASTHMA3` | accuracy | 0.7695 |  |
| `_AGEG5YR` | accuracy | 0.5050 |  |
| `GENHLTH` | accuracy | 0.4998 |  |
| `WEIGHT2` | R2 | -0.0980 |  |
| `MENTHLTH` | R2 | -0.1234 |  |
| `PHYSHLTH` | R2 | -0.1523 |  |

### Single-column leakage for the target (flag ≥ 0.99)

| column | metric | score | flag |
|---|---|---|---|
| `GENHLTH` | AUROC | 0.698 |  |
| `_AGEG5YR` | AUROC | 0.688 |  |
| `_AGE_G` | AUROC | 0.679 |  |
| `_BMI5` | AUROC | 0.650 |  |
| `_AGE65YR` | AUROC | 0.638 |  |
| `_BMI5CAT` | AUROC | 0.632 |  |
| `WTKG3` | AUROC | 0.622 |  |
| `_RFHLTH` | AUROC | 0.621 |  |
| `WEIGHT2` | AUROC | 0.621 |  |
| `PHYSHLTH` | AUROC | 0.597 |  |
| `EXERANY2` | AUROC | 0.588 |  |
| `_TOTINDA` | AUROC | 0.588 |  |
| `_RFBMI5` | AUROC | 0.588 |  |
| `CVDCRHD4` | AUROC | 0.559 |  |
| `CVDINFR4` | AUROC | 0.553 |  |
| `_SMOKER3` | AUROC | 0.549 |  |
| `SMOKE100` | AUROC | 0.544 |  |
| `MENTHLTH` | AUROC | 0.539 |  |
| `CVDSTRK3` | AUROC | 0.534 |  |
| `ASTHMA3` | AUROC | 0.523 |  |
| `HEIGHT3` | AUROC | 0.519 |  |
| `HTIN4` | AUROC | 0.519 |  |
| `HTM4` | AUROC | 0.519 |  |
| `SEXVAR` | AUROC | 0.513 |  |
| `_RFSMOK3` | AUROC | 0.501 |  |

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
| `SEXVAR` | 0.2442 | 1.0414973255099063, 1.440255338666325, 1.93016520286255 |
| `_AGE_G` | 0.7144 | 4.29997806970054, 5.823731138046617, 4.639231172474956 |
| `_AGEG5YR` | 0.9070 | 6.939960525460971, 11.559327845116542, 8.917693517424867 |
| `_AGE65YR` | 0.4608 | 1.659995613940108, 1.9118655690233086, 1.3196155862374779 |
| `GENHLTH` | 0.7228 | 3.319991227880216, 3.319615586237478, 2.330999549327311 |
| `CVDINFR4` | 0.1352 | 1.6721160059817415, 1.3821329088259877, 1.0867703137207294 |
| `CVDCRHD4` | 0.1374 | 1.0881344309766914, 1.3196155862374779, 4.086569267227086 |
| `CVDSTRK3` | 0.0884 | 1.06983479713745, 1.8786970019944658, 1.1745898512471864 |
| `ASTHMA3` | 0.2822 | 1.340004386059892, 1.8345002253363445, 1.5353477680616567 |
| `EXERANY2` | 0.3454 | 1.659995613940108, 1.0881344309766914, 1.5353477680616567 |
| `_TOTINDA` | 0.3454 | 1.659995613940108, 1.0881344309766914, 1.5353477680616567 |
| `SMOKE100` | 0.4898 | 1.0881344309766914, 1.5353477680616567, 1.8035130330437887 |
| `_SMOKER3` | 0.5748 | 3.0881344309766914, 3.0706955361233135, 3.4105390991313667 |
| `_RFSMOK3` | 0.1988 | 1.4646522319383433, 1.1964869669562113, 1.4897858679882408 |
| `_BMI5CAT` | 0.0814 | 2.4822740000815435, 3.8024440943215216, 3.9150337101105337 |
| `_RFBMI5` | 0.0374 | 1.4822740000815435, 1.5768079196382558, 1.4051485536784067 |
| `_RFHLTH` | 0.2868 | 1.659995613940108, 1.3196155862374779, 1.1654997746636555 |
| `DIABETE4` | 0.0000 |  |

### GPT-2 token counts (S42, S46)

- augmented rows: 6,000
- longest serialized row: 210 tokens (median 209)
- S42 `max_length` = ceil(1.3 × longest) = **273**; GPT-2 context 1024 → fits

