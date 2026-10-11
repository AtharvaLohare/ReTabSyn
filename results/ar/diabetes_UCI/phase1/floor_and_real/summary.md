# Floor and real-data reference: diabetes_UCI

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| diabetes_UCI | 0 | floor_and_real | 1000 | 7 | 0.0469 | 0.0601 | 0.0405 | 1.1241 | 0.0000 | 0.7135 | 6 | 0.0589 | 0.0739 | 0.0209 | 1.3354 | 0.0000 | 0.4066 | 0 | - | - | 0.5682 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| diabetes_UCI | 1 | floor_and_real | 1000 | 20 | 0.0583 | 0.0844 | 0.0307 | 1.5192 | 0.0000 | 0.5518 | 4 | 0.0274 | 0.0648 | 0.0274 | 0.9992 | 0.0000 | 0.6856 | 0 | - | - | 0.5598 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| diabetes_UCI | 2 | floor_and_real | 1000 | 10 | 0.0463 | 0.0654 | 0.0420 | - | - | 0.6978 | 16 | 0.0483 | 0.0586 | 0.0217 | 1.1806 | 0.0000 | 0.6454 | 0 | - | - | 0.5623 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
