# ReTabSyn paper datasets: A, B, C (ACTUAL)

Generated 2026-12-03 14:27 from `runs/<setting>/phase1/scores/<label>_s<k>/summary.json` (scored folders with `DONE` only). Mean over seeds 0-2; `(k/3)` marks a mean over fewer seeds, `--` not scored yet. Every number per seed: `results/ar/paper_datasets_abc.csv`.

Settings: 1,000 real rows + SMOTE, and 6,000 real rows (`_n6000`). C = CaRTS calibration DPO on all target rules, adult's selected point. Gap closed = (B - C) / (B - Real) on target-rule error, per seed.

## bean

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.046 | 0.103 | 0.197 | -- |
| held-out-rule error (wMAE, lower better) | 0.047 | 0.114 | 0.207 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.982 | 0.978 | 0.961 | -- |
| unreadable rows | n/a | 0.156 | 0.958 | -- |

C not scored yet. Utility metric: macro_ovr_auroc.

## bean_n6000

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | -- | -- | -- | -- |
| held-out-rule error (wMAE, lower better) | -- | -- | -- | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | -- | -- | -- | -- |
| unreadable rows | n/a | -- | -- | -- |

C not scored yet. Utility metric: ?.

## churn

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.039 | 0.038 | 0.216 | 0.092 (1/3) |
| held-out-rule error (wMAE, lower better) | 0.088 | 0.051 | 0.219 | 0.256 (1/3) |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.770 | 0.762 | 0.719 | 0.724 (1/3) |
| unreadable rows | n/a | 0.025 | 0.072 | 0.027 (1/3) |

C closes **43%** of B's target-rule gap (seeds: 43%). Utility metric: auroc.

## churn_n6000

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.028 | 0.035 | 0.187 | -- |
| held-out-rule error (wMAE, lower better) | 0.035 | 0.051 | 0.198 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.788 | 0.767 | 0.718 | -- |
| unreadable rows | n/a | 0.023 | 0.006 | -- |

C not scored yet. Utility metric: auroc.

## htru2

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.048 | 0.065 | 0.173 | -- |
| held-out-rule error (wMAE, lower better) | 0.045 | 0.077 | 0.208 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.953 | 0.955 | 0.949 | -- |
| unreadable rows | n/a | 0.089 | 0.492 | -- |

C not scored yet. Utility metric: auroc.

## htru2_n6000

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.025 | 0.054 | 0.152 | -- |
| held-out-rule error (wMAE, lower better) | 0.024 | 0.074 | 0.157 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.959 | 0.953 | 0.950 | -- |
| unreadable rows | n/a | 0.012 | 0.821 | -- |

C not scored yet. Utility metric: auroc.

## magic

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.047 | 0.055 | 0.113 | -- |
| held-out-rule error (wMAE, lower better) | 0.050 | 0.063 | 0.123 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.845 | 0.821 | 0.808 | -- |
| unreadable rows | n/a | 0.166 | 0.030 | -- |

C not scored yet. Utility metric: auroc.

## magic_n6000

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.026 | 0.042 | 0.081 | -- |
| held-out-rule error (wMAE, lower better) | 0.028 | 0.046 | 0.089 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.861 | 0.816 | 0.798 | -- |
| unreadable rows | n/a | 0.023 | 0.030 | -- |

C not scored yet. Utility metric: auroc.

## shoppers

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.040 (2/3) | 0.060 (2/3) | 0.140 (2/3) | -- |
| held-out-rule error (wMAE, lower better) | 0.042 (2/3) | 0.066 (2/3) | 0.152 (2/3) | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.822 (2/3) | 0.805 (2/3) | 0.795 (2/3) | -- |
| unreadable rows | n/a | 0.085 (2/3) | 0.605 (2/3) | -- |

C not scored yet. Utility metric: auroc.

## shoppers_n6000

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | -- | -- | -- | -- |
| held-out-rule error (wMAE, lower better) | -- | -- | -- | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | -- | -- | -- | -- |
| unreadable rows | n/a | -- | -- | -- |

C not scored yet. Utility metric: ?.

## obesity

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.067 | 0.097 | 0.185 | -- |
| held-out-rule error (wMAE, lower better) | 0.073 | 0.111 | 0.209 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.965 | 0.928 | 0.790 | -- |
| unreadable rows | n/a | 0.077 | 0.183 | -- |

C not scored yet. Utility metric: macro_ovr_auroc.

## wilt

| | Real | GReaT (A) | ReTabSyn (B) | CaRTS (C, all rules) |
|---|---|---|---|---|
| target-rule error (wMAE, lower better) | 0.058 | 0.049 | 0.142 | -- |
| held-out-rule error (wMAE, lower better) | 0.064 | 0.062 | 0.117 | -- |
| utility (AUROC; macro one-vs-rest for multiclass) | 0.921 | 0.888 | 0.704 | -- |
| unreadable rows | n/a | 0.015 | 0.066 | -- |

C not scored yet. Utility metric: auroc.
