# Profile: adult

- card: `adult.yaml`, status **CONFIRMED**, sha256 `3b348862e661b136…`
- role: reference; target `income` (binary)
- source rows: 48,842; pool 36,177; test 9,045 (never read in Part B)
- the profiler decides nothing (protocol §13 G5): every line below is a flag.

## Recommendations and flags

1. dependency `education` -> `education-num` (share 1.0000, 16 values): consider transaction_exclude
2. dependency `education-num` -> `education` (share 1.0000, 16 values): consider transaction_exclude
3. `education` is determined by the other columns (accuracy 1.0000): consider transaction_exclude
4. `education-num` is determined by the other columns (R2 1.0000): consider transaction_exclude

## Part A: the whole source file, one column at a time

| column | dtype | distinct | missing | top values (share) | min | 5 largest |
|---|---|---|---|---|---|---|
| `age` | int64 | 74 | 0 (0.0000) | 36 0.028; 35 0.027; 33 0.027; 23 0.027; 31 0.027 | 17 | 90, 89, 88, 87, 86 |
| `workclass` | object | 8 | 2799 (0.0573) | 'Private' 0.694; 'Self-emp-not-inc' 0.079; 'Local-gov' 0.064; 'State-gov' 0.041; 'Self-emp-inc' 0.035 |  |  |
| `fnlwgt` | int64 | 28523 | 0 (0.0000) | 203488 0.000; 120277 0.000; 190290 0.000; 125892 0.000; 126569 0.000 | 12285 | 1490400, 1484705, 1455435, 1366120, 1268339 |
| `education` | object | 16 | 0 (0.0000) | 'HS-grad' 0.323; 'Some-college' 0.223; 'Bachelors' 0.164; 'Masters' 0.054; 'Assoc-voc' 0.042 |  |  |
| `education-num` | int64 | 16 | 0 (0.0000) | 9 0.323; 10 0.223; 13 0.164; 14 0.054; 11 0.042 | 1 | 16, 15, 14, 13, 12 |
| `marital-status` | object | 7 | 0 (0.0000) | 'Married-civ-spouse' 0.458; 'Never-married' 0.330; 'Divorced' 0.136; 'Separated' 0.031; 'Widowed' 0.031 |  |  |
| `occupation` | object | 14 | 2809 (0.0575) | 'Prof-specialty' 0.126; 'Craft-repair' 0.125; 'Exec-managerial' 0.125; 'Adm-clerical' 0.115; 'Sales' 0.113 |  |  |
| `relationship` | object | 6 | 0 (0.0000) | 'Husband' 0.404; 'Not-in-family' 0.258; 'Own-child' 0.155; 'Unmarried' 0.105; 'Wife' 0.048 |  |  |
| `race` | object | 5 | 0 (0.0000) | 'White' 0.855; 'Black' 0.096; 'Asian-Pac-Islander' 0.031; 'Amer-Indian-Eskimo' 0.010; 'Other' 0.008 |  |  |
| `sex` | object | 2 | 0 (0.0000) | 'Male' 0.668; 'Female' 0.332 |  |  |
| `capital-gain` | int64 | 123 | 0 (0.0000) | 0 0.917; 15024 0.011; 7688 0.008; 7298 0.007; 99999 0.005 | 0 | 99999, 41310, 34095, 27828, 25236 |
| `capital-loss` | int64 | 99 | 0 (0.0000) | 0 0.953; 1902 0.006; 1977 0.005; 1887 0.005; 2415 0.001 | 0 | 4356, 3900, 3770, 3683, 3175 |
| `hours-per-week` | int64 | 96 | 0 (0.0000) | 40 0.467; 50 0.087; 45 0.056; 60 0.045; 35 0.040 | 1 | 99, 98, 97, 96, 95 |
| `native-country` | object | 41 | 857 (0.0175) | 'United-States' 0.897; 'Mexico' 0.019; 'Philippines' 0.006; 'Germany' 0.004; 'Puerto-Rico' 0.004 |  |  |
| `income` | object | 4 | 0 (0.0000) | '<=50K' 0.506; '<=50K.' 0.255; '>50K' 0.161; '>50K.' 0.079 |  |  |

Target `income` in the whole source file: <=50K 24,720, <=50K. 12,435, >50K 7,841, >50K. 3,846

## Part B: the pool only

### Types (S15 proposal) and top-value shares (S14)

| column | dtype | distinct | proposed | card | top-value share |
|---|---|---|---|---|---|
| `age` | int64 | 73 | numeric | numeric | 0.0282 |
| `workclass` | object | 7 | categorical | categorical | 0.7362 |
| `fnlwgt` | int64 | 23065 | numeric | numeric | 0.0005 |
| `education` | object | 16 | categorical | categorical | 0.3256 |
| `education-num` | int64 | 16 | numeric | numeric | 0.3256 |
| `marital-status` | object | 7 | categorical | categorical | 0.4673 |
| `occupation` | object | 14 | categorical | categorical | 0.1335 |
| `relationship` | object | 6 | categorical | categorical | 0.4151 |
| `race` | object | 5 | categorical | categorical | 0.8614 |
| `sex` | object | 2 | categorical | categorical | 0.6765 |
| `capital-gain` | int64 | 119 | numeric | numeric | 0.9172 |
| `capital-loss` | int64 | 92 | numeric | numeric | 0.9533 |
| `hours-per-week` | int64 | 96 | numeric | numeric | 0.4722 |
| `native-country` | object | 41 | categorical | categorical | 0.9130 |
| `income` | object | 2 | categorical | categorical | 0.7538 |

### Single-column dependencies (share ≥ 0.99)

| X | Y | share | values of X |
|---|---|---|---|
| `education` | `education-num` | 1.0000 | 16 |
| `education-num` | `education` | 1.0000 | 16 |

### Multi-column determination (flag ≥ 0.999)

| column | metric | score | flag |
|---|---|---|---|
| `education` | accuracy | 1.0000 | FLAG |
| `education-num` | R2 | 1.0000 | FLAG |
| `native-country` | accuracy | 0.9106 |  |
| `race` | accuracy | 0.8397 |  |
| `sex` | accuracy | 0.8217 |  |
| `income` | accuracy | 0.8209 |  |
| `marital-status` | accuracy | 0.8173 |  |
| `relationship` | accuracy | 0.7507 |  |
| `workclass` | accuracy | 0.6828 |  |
| `occupation` | accuracy | 0.2720 |  |
| `age` | R2 | 0.2474 |  |
| `hours-per-week` | R2 | -0.0161 |  |
| `capital-gain` | R2 | -0.2096 |  |
| `fnlwgt` | R2 | -0.2646 |  |
| `capital-loss` | R2 | -0.2915 |  |

### Single-column leakage for the target (flag ≥ 0.99)

| column | metric | score | flag |
|---|---|---|---|
| `relationship` | AUROC | 0.778 |  |
| `marital-status` | AUROC | 0.769 |  |
| `occupation` | AUROC | 0.723 |  |
| `education` | AUROC | 0.714 |  |
| `education-num` | AUROC | 0.711 |  |
| `age` | AUROC | 0.706 |  |
| `hours-per-week` | AUROC | 0.666 |  |
| `sex` | AUROC | 0.616 |  |
| `capital-gain` | AUROC | 0.590 |  |
| `workclass` | AUROC | 0.568 |  |
| `race` | AUROC | 0.538 |  |
| `fnlwgt` | AUROC | 0.531 |  |
| `native-country` | AUROC | 0.530 |  |
| `capital-loss` | AUROC | 0.500 |  |

### SMOTE check (seed 0 training rows, protocol §6 step 1)

**as carded** — 1000 real + 5000 SMOTE rows; integer columns: `age`, `fnlwgt`, `education-num`, `capital-gain`, `capital-loss`, `hours-per-week`

| column | share of SMOTE values never seen in the training rows | examples |
|---|---|---|
| `workclass` | 0.0000 |  |
| `education` | 0.0000 |  |
| `marital-status` | 0.0000 |  |
| `occupation` | 0.0000 |  |
| `relationship` | 0.0000 |  |
| `race` | 0.0000 |  |
| `sex` | 0.0000 |  |
| `native-country` | 0.0000 |  |
| `income` | 0.0000 |  |

### GPT-2 token counts (S42, S46)

- augmented rows: 6,000
- longest serialized row: 109 tokens (median 94)
- S42 `max_length` = ceil(1.3 × longest) = **142**; GPT-2 context 1024 → fits

