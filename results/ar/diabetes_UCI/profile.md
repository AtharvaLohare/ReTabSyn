# Profile: diabetes_UCI

- card: `diabetes_UCI.yaml`, status **CONFIRMED**, sha256 `8501e6b8702de81b…`
- role: study; target `readmitted` (multiclass)
- source rows: 101,101; pool 80,880; test 20,221 (never read in Part B)
- the profiler decides nothing (protocol §13 G5): every line below is a flag.

## Recommendations and flags

1. type of `time_in_hospital`: the card says numeric, S15 proposes categorical (dtype int64, 14 distinct values in the pool)
2. type of `num_procedures`: the card says numeric, S15 proposes categorical (dtype int64, 7 distinct values in the pool)
3. near-constant column `nateglinide`: top value 'No' covers 0.993 of the pool; S14 drops it from the transaction view
4. near-constant column `chlorpropamide`: top value 'No' covers 0.999 of the pool; S14 drops it from the transaction view
5. near-constant column `acetohexamide`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
6. near-constant column `tolbutamide`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
7. near-constant column `acarbose`: top value 'No' covers 0.997 of the pool; S14 drops it from the transaction view
8. near-constant column `miglitol`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
9. near-constant column `troglitazone`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
10. near-constant column `tolazamide`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
11. near-constant column `glyburide-metformin`: top value 'No' covers 0.993 of the pool; S14 drops it from the transaction view
12. near-constant column `glipizide-metformin`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
13. near-constant column `glimepiride-pioglitazone`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
14. near-constant column `metformin-rosiglitazone`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
15. near-constant column `metformin-pioglitazone`: top value 'No' covers 1.000 of the pool; S14 drops it from the transaction view
16. 429 further dependency flags are trivial: their right-hand column is near-constant, so almost any column "determines" it (`acarbose`, `acetohexamide`, `chlorpropamide`, `glimepiride-pioglitazone`, `glipizide-metformin`, `glyburide-metformin`, `metformin-pioglitazone`, `metformin-rosiglitazone`, `miglitol`, `nateglinide`, `tolazamide`, `tolbutamide`, `troglitazone`). S14 drops such a column from the transaction view by itself; the full list is in profile.json
17. `chlorpropamide` is determined by the other columns (accuracy 0.9993): consider transaction_exclude
18. `acetohexamide` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
19. `tolbutamide` is determined by the other columns (accuracy 0.9997): consider transaction_exclude
20. `miglitol` is determined by the other columns (accuracy 0.9997): consider transaction_exclude
21. `troglitazone` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
22. `tolazamide` is determined by the other columns (accuracy 0.9996): consider transaction_exclude
23. `glipizide-metformin` is determined by the other columns (accuracy 0.9999): consider transaction_exclude
24. `glimepiride-pioglitazone` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
25. `metformin-rosiglitazone` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
26. `metformin-pioglitazone` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
27. `diabetesMed` is determined by the other columns (accuracy 0.9996): consider transaction_exclude

## Part A: the whole source file, one column at a time

| column | dtype | distinct | missing | top values (share) | min | 5 largest |
|---|---|---|---|---|---|---|
| `gender` | object | 3 | 0 (0.0000) | 'Female' 0.538; 'Male' 0.462; 'Unknown/Invalid' 0.000 |  |  |
| `age` | object | 10 | 0 (0.0000) | '[70-80)' 0.256; '[60-70)' 0.221; '[50-60)' 0.170; '[80-90)' 0.169; '[40-50)' 0.095 |  |  |
| `time_in_hospital` | int64 | 14 | 0 (0.0000) | 3 0.175; 2 0.170; 1 0.140; 4 0.137; 5 0.098 | 1 | 14, 13, 12, 11, 10 |
| `num_lab_procedures` | int64 | 118 | 0 (0.0000) | 1 0.031; 43 0.028; 44 0.025; 45 0.023; 38 0.022 | 1 | 132, 129, 126, 121, 120 |
| `num_procedures` | int64 | 7 | 0 (0.0000) | 0 0.458; 1 0.204; 2 0.125; 3 0.093; 6 0.048 | 0 | 6, 5, 4, 3, 2 |
| `num_medications` | int64 | 75 | 0 (0.0000) | 13 0.060; 12 0.059; 11 0.057; 15 0.057; 14 0.056 | 1 | 81, 79, 75, 74, 72 |
| `number_outpatient` | int64 | 39 | 0 (0.0000) | 0 0.835; 1 0.084; 2 0.035; 3 0.020; 4 0.011 | 0 | 42, 40, 39, 38, 37 |
| `number_emergency` | int64 | 33 | 0 (0.0000) | 0 0.888; 1 0.075; 2 0.020; 3 0.007; 4 0.004 | 0 | 76, 64, 63, 54, 46 |
| `number_inpatient` | int64 | 21 | 0 (0.0000) | 0 0.665; 1 0.192; 2 0.074; 3 0.034; 4 0.016 | 0 | 21, 19, 18, 17, 16 |
| `number_diagnoses` | int64 | 16 | 0 (0.0000) | 9 0.486; 5 0.112; 8 0.104; 7 0.102; 6 0.100 | 1 | 16, 15, 14, 13, 12 |
| `metformin` | object | 4 | 0 (0.0000) | 'No' 0.804; 'Steady' 0.180; 'Up' 0.010; 'Down' 0.006 |  |  |
| `repaglinide` | object | 4 | 0 (0.0000) | 'No' 0.987; 'Steady' 0.011; 'Up' 0.001; 'Down' 0.000 |  |  |
| `nateglinide` | object | 4 | 0 (0.0000) | 'No' 0.993; 'Steady' 0.006; 'Up' 0.000; 'Down' 0.000 |  |  |
| `chlorpropamide` | object | 4 | 0 (0.0000) | 'No' 0.999; 'Steady' 0.001; 'Up' 0.000; 'Down' 0.000 |  |  |
| `glimepiride` | object | 4 | 0 (0.0000) | 'No' 0.951; 'Steady' 0.044; 'Up' 0.003; 'Down' 0.002 |  |  |
| `acetohexamide` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `glipizide` | object | 4 | 0 (0.0000) | 'No' 0.879; 'Steady' 0.109; 'Up' 0.007; 'Down' 0.005 |  |  |
| `glyburide` | object | 4 | 0 (0.0000) | 'No' 0.898; 'Steady' 0.089; 'Up' 0.008; 'Down' 0.005 |  |  |
| `tolbutamide` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `pioglitazone` | object | 4 | 0 (0.0000) | 'No' 0.929; 'Steady' 0.068; 'Up' 0.002; 'Down' 0.001 |  |  |
| `rosiglitazone` | object | 4 | 0 (0.0000) | 'No' 0.938; 'Steady' 0.059; 'Up' 0.002; 'Down' 0.001 |  |  |
| `acarbose` | object | 4 | 0 (0.0000) | 'No' 0.997; 'Steady' 0.003; 'Up' 0.000; 'Down' 0.000 |  |  |
| `miglitol` | object | 4 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000; 'Down' 0.000; 'Up' 0.000 |  |  |
| `troglitazone` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `tolazamide` | object | 3 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000; 'Up' 0.000 |  |  |
| `insulin` | object | 4 | 0 (0.0000) | 'No' 0.466; 'Steady' 0.303; 'Down' 0.120; 'Up' 0.111 |  |  |
| `glyburide-metformin` | object | 4 | 0 (0.0000) | 'No' 0.993; 'Steady' 0.007; 'Up' 0.000; 'Down' 0.000 |  |  |
| `glipizide-metformin` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `glimepiride-pioglitazone` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `metformin-rosiglitazone` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `metformin-pioglitazone` | object | 2 | 0 (0.0000) | 'No' 1.000; 'Steady' 0.000 |  |  |
| `change` | object | 2 | 0 (0.0000) | 'No' 0.542; 'Ch' 0.458 |  |  |
| `diabetesMed` | object | 2 | 0 (0.0000) | 'Yes' 0.769; 'No' 0.231 |  |  |
| `readmitted` | object | 3 | 0 (0.0000) | 'NO' 0.539; '>30' 0.349; '<30' 0.112 |  |  |

Target `readmitted` in the whole source file: NO 54,530, >30 35,290, <30 11,281

## Part B: the pool only

### Types (S15 proposal) and top-value shares (S14)

| column | dtype | distinct | proposed | card | top-value share |
|---|---|---|---|---|---|
| `gender` | object | 3 | categorical | categorical | 0.5377 |
| `age` | object | 10 | categorical | categorical | 0.2561 |
| `time_in_hospital` | int64 | 14 | categorical **differs** | numeric | 0.1763 |
| `num_lab_procedures` | int64 | 116 | numeric | numeric | 0.0313 |
| `num_procedures` | int64 | 7 | categorical **differs** | numeric | 0.4575 |
| `num_medications` | int64 | 74 | numeric | numeric | 0.0602 |
| `number_outpatient` | int64 | 37 | numeric | numeric | 0.8356 |
| `number_emergency` | int64 | 31 | numeric | numeric | 0.8888 |
| `number_inpatient` | int64 | 20 | numeric | numeric | 0.6644 |
| `number_diagnoses` | int64 | 16 | numeric | numeric | 0.4856 |
| `metformin` | object | 4 | categorical | categorical | 0.8043 |
| `repaglinide` | object | 4 | categorical | categorical | 0.9873 |
| `nateglinide` | object | 4 | categorical | categorical | 0.9933 **flag** |
| `chlorpropamide` | object | 4 | categorical | categorical | 0.9991 **flag** |
| `glimepiride` | object | 4 | categorical | categorical | 0.9510 |
| `acetohexamide` | object | 2 | categorical | categorical | 1.0000 **flag** |
| `glipizide` | object | 4 | categorical | categorical | 0.8791 |
| `glyburide` | object | 4 | categorical | categorical | 0.8978 |
| `tolbutamide` | object | 2 | categorical | categorical | 0.9998 **flag** |
| `pioglitazone` | object | 4 | categorical | categorical | 0.9283 |
| `rosiglitazone` | object | 4 | categorical | categorical | 0.9385 |
| `acarbose` | object | 4 | categorical | categorical | 0.9970 **flag** |
| `miglitol` | object | 4 | categorical | categorical | 0.9997 **flag** |
| `troglitazone` | object | 2 | categorical | categorical | 1.0000 **flag** |
| `tolazamide` | object | 3 | categorical | categorical | 0.9996 **flag** |
| `insulin` | object | 4 | categorical | categorical | 0.4673 |
| `glyburide-metformin` | object | 4 | categorical | categorical | 0.9930 **flag** |
| `glipizide-metformin` | object | 2 | categorical | categorical | 0.9999 **flag** |
| `glimepiride-pioglitazone` | object | 2 | categorical | categorical | 1.0000 **flag** |
| `metformin-rosiglitazone` | object | 2 | categorical | categorical | 1.0000 **flag** |
| `metformin-pioglitazone` | object | 2 | categorical | categorical | 1.0000 **flag** |
| `change` | object | 2 | categorical | categorical | 0.5418 |
| `diabetesMed` | object | 2 | categorical | categorical | 0.7680 |
| `readmitted` | object | 3 | categorical | categorical | 0.5404 |

### Single-column dependencies (share ≥ 0.99)

0 flags with a right-hand column that is not near-constant, 429 trivial ones (a near-constant Y is "determined" by almost any X; S14 drops it anyway). The complete list is in `profile.json`.

| X | Y | share | values of X | trivial |
|---|---|---|---|---|
| `gender` | `nateglinide` | 0.9933 | 3 | trivial |
| `gender` | `chlorpropamide` | 0.9991 | 3 | trivial |
| `gender` | `acetohexamide` | 1.0000 | 3 | trivial |
| `gender` | `tolbutamide` | 0.9998 | 3 | trivial |
| `gender` | `acarbose` | 0.9970 | 3 | trivial |
| `gender` | `miglitol` | 0.9997 | 3 | trivial |
| `gender` | `troglitazone` | 1.0000 | 3 | trivial |
| `gender` | `tolazamide` | 0.9996 | 3 | trivial |
| `gender` | `glyburide-metformin` | 0.9930 | 3 | trivial |
| `gender` | `glipizide-metformin` | 0.9999 | 3 | trivial |
| `gender` | `glimepiride-pioglitazone` | 1.0000 | 3 | trivial |
| `gender` | `metformin-rosiglitazone` | 1.0000 | 3 | trivial |
| `gender` | `metformin-pioglitazone` | 1.0000 | 3 | trivial |
| `age` | `nateglinide` | 0.9933 | 10 | trivial |
| `age` | `chlorpropamide` | 0.9991 | 10 | trivial |
| `age` | `acetohexamide` | 1.0000 | 10 | trivial |
| `age` | `tolbutamide` | 0.9998 | 10 | trivial |
| `age` | `acarbose` | 0.9970 | 10 | trivial |
| `age` | `miglitol` | 0.9997 | 10 | trivial |
| `age` | `troglitazone` | 1.0000 | 10 | trivial |
| … | … | … | … | 409 more trivial flags |

### Multi-column determination (flag ≥ 0.999)

| column | metric | score | flag |
|---|---|---|---|
| `acetohexamide` | accuracy | 1.0000 | FLAG |
| `metformin-rosiglitazone` | accuracy | 1.0000 | FLAG |
| `glimepiride-pioglitazone` | accuracy | 1.0000 | FLAG |
| `metformin-pioglitazone` | accuracy | 1.0000 | FLAG |
| `troglitazone` | accuracy | 1.0000 | FLAG |
| `glipizide-metformin` | accuracy | 0.9999 | FLAG |
| `tolbutamide` | accuracy | 0.9997 | FLAG |
| `miglitol` | accuracy | 0.9997 | FLAG |
| `diabetesMed` | accuracy | 0.9996 | FLAG |
| `tolazamide` | accuracy | 0.9996 | FLAG |
| `chlorpropamide` | accuracy | 0.9993 | FLAG |
| `change` | accuracy | 0.9984 |  |
| `acarbose` | accuracy | 0.9969 |  |
| `glyburide-metformin` | accuracy | 0.9954 |  |
| `nateglinide` | accuracy | 0.9954 |  |
| `repaglinide` | accuracy | 0.9923 |  |
| `glimepiride` | accuracy | 0.9721 |  |
| `rosiglitazone` | accuracy | 0.9524 |  |
| `pioglitazone` | accuracy | 0.9512 |  |
| `glyburide` | accuracy | 0.9481 |  |
| `glipizide` | accuracy | 0.9392 |  |
| `metformin` | accuracy | 0.8837 |  |
| `insulin` | accuracy | 0.7620 |  |
| `gender` | accuracy | 0.5240 |  |
| `readmitted` | accuracy | 0.4754 |  |
| `num_medications` | R2 | 0.2314 |  |
| `age` | accuracy | 0.2202 |  |
| `time_in_hospital` | R2 | 0.0285 |  |
| `number_diagnoses` | R2 | -0.0987 |  |
| `num_procedures` | R2 | -0.1014 |  |
| `number_emergency` | R2 | -0.1107 |  |
| `number_inpatient` | R2 | -0.1204 |  |
| `num_lab_procedures` | R2 | -0.1415 |  |
| `number_outpatient` | R2 | -0.2285 |  |

### Single-column leakage for the target (flag ≥ 0.99)

| column | metric | score | flag |
|---|---|---|---|
| `number_inpatient` | macro AUROC | 0.563 |  |
| `number_diagnoses` | macro AUROC | 0.550 |  |
| `num_medications` | macro AUROC | 0.544 |  |
| `time_in_hospital` | macro AUROC | 0.532 |  |
| `insulin` | macro AUROC | 0.530 |  |
| `num_lab_procedures` | macro AUROC | 0.524 |  |
| `age` | macro AUROC | 0.523 |  |
| `diabetesMed` | macro AUROC | 0.521 |  |
| `change` | macro AUROC | 0.519 |  |
| `num_procedures` | macro AUROC | 0.517 |  |
| `number_emergency` | macro AUROC | 0.517 |  |
| `number_outpatient` | macro AUROC | 0.517 |  |
| `metformin` | macro AUROC | 0.510 |  |
| `gender` | macro AUROC | 0.506 |  |
| `glipizide` | macro AUROC | 0.505 |  |
| `pioglitazone` | macro AUROC | 0.504 |  |
| `rosiglitazone` | macro AUROC | 0.503 |  |
| `glimepiride` | macro AUROC | 0.502 |  |
| `repaglinide` | macro AUROC | 0.502 |  |
| `glyburide` | macro AUROC | 0.502 |  |
| `acarbose` | macro AUROC | 0.501 |  |
| `glyburide-metformin` | macro AUROC | 0.501 |  |
| `nateglinide` | macro AUROC | 0.500 |  |
| `chlorpropamide` | macro AUROC | 0.500 |  |
| `miglitol` | macro AUROC | 0.500 |  |
| `tolazamide` | macro AUROC | 0.500 |  |
| `tolbutamide` | macro AUROC | 0.500 |  |
| `glipizide-metformin` | macro AUROC | 0.500 |  |
| `troglitazone` | macro AUROC | 0.500 |  |
| `acetohexamide` | macro AUROC | 0.500 |  |
| `glimepiride-pioglitazone` | macro AUROC | 0.500 |  |
| `metformin-rosiglitazone` | macro AUROC | 0.500 |  |
| `metformin-pioglitazone` | macro AUROC | 0.500 |  |

### SMOTE check (seed 0 training rows, protocol §6 step 1)

**as carded** — 1000 real + 5000 SMOTE rows; integer columns: `time_in_hospital`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`, `number_diagnoses`

| column | share of SMOTE values never seen in the training rows | examples |
|---|---|---|
| `gender` | 0.0000 |  |
| `age` | 0.0000 |  |
| `metformin` | 0.0000 |  |
| `repaglinide` | 0.0000 |  |
| `nateglinide` | 0.0000 |  |
| `chlorpropamide` | 0.0000 |  |
| `glimepiride` | 0.0000 |  |
| `acetohexamide` | 0.0000 |  |
| `glipizide` | 0.0000 |  |
| `glyburide` | 0.0000 |  |
| `tolbutamide` | 0.0000 |  |
| `pioglitazone` | 0.0000 |  |
| `rosiglitazone` | 0.0000 |  |
| `acarbose` | 0.0000 |  |
| `miglitol` | 0.0000 |  |
| `troglitazone` | 0.0000 |  |
| `tolazamide` | 0.0000 |  |
| `insulin` | 0.0000 |  |
| `glyburide-metformin` | 0.0000 |  |
| `glipizide-metformin` | 0.0000 |  |
| `glimepiride-pioglitazone` | 0.0000 |  |
| `metformin-rosiglitazone` | 0.0000 |  |
| `metformin-pioglitazone` | 0.0000 |  |
| `change` | 0.0000 |  |
| `diabetesMed` | 0.0000 |  |
| `readmitted` | 0.0000 |  |

### GPT-2 token counts (S42, S46)

- augmented rows: 6,000
- longest serialized row: 256 tokens (median 252)
- S42 `max_length` = ceil(1.3 × longest) = **333**; GPT-2 context 1024 → fits

