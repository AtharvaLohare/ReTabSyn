# Profile: bank

- card: `bank.yaml`, status **DRAFT**, sha256 `8b11351e51145f94…`
- role: study; target `y` (binary)
- source rows: 45,211; pool 36,168; test 9,043 (never read in Part B)
- the profiler decides nothing (protocol §13 G5): every line below is a flag.

## Recommendations and flags

No flag: every check is inside its threshold.

## Part A: the whole source file, one column at a time

| column | dtype | distinct | missing | top values (share) | min | 5 largest |
|---|---|---|---|---|---|---|
| `age` | int64 | 77 | 0 (0.0000) | 32 0.046; 31 0.044; 33 0.044; 34 0.043; 35 0.042 | 18 | 95, 94, 93, 92, 90 |
| `job` | object | 12 | 0 (0.0000) | 'blue-collar' 0.215; 'management' 0.209; 'technician' 0.168; 'admin.' 0.114; 'services' 0.092 |  |  |
| `marital` | object | 3 | 0 (0.0000) | 'married' 0.602; 'single' 0.283; 'divorced' 0.115 |  |  |
| `education` | object | 4 | 0 (0.0000) | 'secondary' 0.513; 'tertiary' 0.294; 'primary' 0.152; 'unknown' 0.041 |  |  |
| `default` | object | 2 | 0 (0.0000) | 'no' 0.982; 'yes' 0.018 |  |  |
| `balance` | int64 | 7168 | 0 (0.0000) | 0 0.078; 1 0.004; 2 0.003; 4 0.003; 3 0.003 | -8019 | 102127, 98417, 81204, 71188, 66721 |
| `housing` | object | 2 | 0 (0.0000) | 'yes' 0.556; 'no' 0.444 |  |  |
| `loan` | object | 2 | 0 (0.0000) | 'no' 0.840; 'yes' 0.160 |  |  |
| `contact` | object | 3 | 0 (0.0000) | 'cellular' 0.648; 'unknown' 0.288; 'telephone' 0.064 |  |  |
| `day` | int64 | 31 | 0 (0.0000) | 20 0.061; 18 0.051; 21 0.045; 17 0.043; 6 0.043 | 1 | 31, 30, 29, 28, 27 |
| `month` | object | 12 | 0 (0.0000) | 'may' 0.304; 'jul' 0.153; 'aug' 0.138; 'jun' 0.118; 'nov' 0.088 |  |  |
| `duration` | int64 | 1573 | 0 (0.0000) | 124 0.004; 90 0.004; 89 0.004; 122 0.004; 114 0.004 | 0 | 4918, 3881, 3785, 3422, 3366 |
| `campaign` | int64 | 48 | 0 (0.0000) | 1 0.388; 2 0.277; 3 0.122; 4 0.078; 5 0.039 | 1 | 63, 58, 55, 51, 50 |
| `pdays` | int64 | 559 | 0 (0.0000) | -1 0.817; 182 0.004; 92 0.003; 183 0.003; 91 0.003 | -1 | 871, 854, 850, 842, 838 |
| `previous` | int64 | 41 | 0 (0.0000) | 0 0.817; 1 0.061; 2 0.047; 3 0.025; 4 0.016 | 0 | 275, 58, 55, 51, 41 |
| `poutcome` | object | 4 | 0 (0.0000) | 'unknown' 0.817; 'failure' 0.108; 'other' 0.041; 'success' 0.033 |  |  |
| `y` | object | 2 | 0 (0.0000) | 'no' 0.883; 'yes' 0.117 |  |  |

Target `y` in the whole source file: no 39,922, yes 5,289

## Part B: the pool only

### Types (S15 proposal) and top-value shares (S14)

| column | dtype | distinct | proposed | card | top-value share |
|---|---|---|---|---|---|
| `age` | int64 | 77 | numeric | numeric | 0.0460 |
| `job` | object | 12 | categorical | categorical | 0.2158 |
| `marital` | object | 3 | categorical | categorical | 0.6029 |
| `education` | object | 4 | categorical | categorical | 0.5162 |
| `default` | object | 2 | categorical | categorical | 0.9813 |
| `balance` | int64 | 6652 | numeric | numeric | 0.0774 |
| `housing` | object | 2 | categorical | categorical | 0.5567 |
| `loan` | object | 2 | categorical | categorical | 0.8387 |
| `contact` | object | 3 | categorical | categorical | 0.6488 |
| `day` | int64 | 31 | numeric | numeric | 0.0618 |
| `month` | object | 12 | categorical | categorical | 0.3031 |
| `campaign` | int64 | 47 | numeric | numeric | 0.3887 |
| `pdays` | int64 | 529 | numeric | numeric | 0.8172 |
| `previous` | int64 | 40 | numeric | numeric | 0.8172 |
| `poutcome` | object | 4 | categorical | categorical | 0.8173 |
| `y` | object | 2 | categorical | categorical | 0.8839 |

### Single-column dependencies (share ≥ 0.99)

None.

### Multi-column determination (flag ≥ 0.999)

| column | metric | score | flag |
|---|---|---|---|
| `default` | accuracy | 0.9754 |  |
| `poutcome` | accuracy | 0.9245 |  |
| `y` | accuracy | 0.8682 |  |
| `contact` | accuracy | 0.8505 |  |
| `pdays` | R2 | 0.7833 |  |
| `loan` | accuracy | 0.7825 |  |
| `housing` | accuracy | 0.7326 |  |
| `month` | accuracy | 0.6800 |  |
| `education` | accuracy | 0.6079 |  |
| `marital` | accuracy | 0.5827 |  |
| `job` | accuracy | 0.3638 |  |
| `age` | R2 | 0.2333 |  |
| `day` | R2 | 0.1118 |  |
| `previous` | R2 | 0.0550 |  |
| `campaign` | R2 | -0.0416 |  |
| `balance` | R2 | -0.2340 |  |

### Single-column leakage for the target (flag ≥ 0.99)

| column | metric | score | flag |
|---|---|---|---|
| `month` | AUROC | 0.657 |  |
| `poutcome` | AUROC | 0.615 |  |
| `contact` | AUROC | 0.611 |  |
| `housing` | AUROC | 0.609 |  |
| `job` | AUROC | 0.602 |  |
| `age` | AUROC | 0.597 |  |
| `balance` | AUROC | 0.590 |  |
| `day` | AUROC | 0.579 |  |
| `previous` | AUROC | 0.575 |  |
| `education` | AUROC | 0.557 |  |
| `pdays` | AUROC | 0.557 |  |
| `campaign` | AUROC | 0.553 |  |
| `marital` | AUROC | 0.550 |  |
| `loan` | AUROC | 0.538 |  |
| `default` | AUROC | 0.505 |  |

### SMOTE check (seed 0 training rows, protocol §6 step 1)

**as carded** — 1000 real + 5000 SMOTE rows; integer columns: `age`, `balance`, `day`, `campaign`, `pdays`, `previous`

| column | share of SMOTE values never seen in the training rows | examples |
|---|---|---|
| `job` | 0.0000 |  |
| `marital` | 0.0000 |  |
| `education` | 0.0000 |  |
| `default` | 0.0000 |  |
| `housing` | 0.0000 |  |
| `loan` | 0.0000 |  |
| `contact` | 0.0000 |  |
| `month` | 0.0000 |  |
| `poutcome` | 0.0000 |  |
| `y` | 0.0000 |  |

### GPT-2 token counts (S42, S46)

- augmented rows: 6,000
- longest serialized row: 72 tokens (median 69)
- S42 `max_length` = ceil(1.3 × longest) = **94**; GPT-2 context 1024 → fits

