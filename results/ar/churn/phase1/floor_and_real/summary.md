# Floor and real-data reference: churn

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| churn | 0 | floor_and_real | 1000 | 19 | 0.0325 | 0.0403 | -0.0069 | 1.0148 | 0.0000 | 0.7758 | 5 | 0.0782 | 0.0952 | 0.0689 | 1.0750 | 0.0000 | 0.6553 | 0 | 0.0000 | 0.0000 | 0.7681 | auroc | 0.0000 | 0.0000 | 1.0000 |
| churn | 1 | floor_and_real | 1000 | 18 | 0.0513 | 0.0605 | 0.0471 | 0.8201 | 0.0000 | 0.9922 | 11 | 0.0672 | 0.0843 | 0.0543 | 0.8487 | 0.0000 | 0.6887 | 0 | 0.0000 | 0.0000 | 0.7675 | auroc | 0.0000 | 0.0000 | 1.0000 |
| churn | 2 | floor_and_real | 1000 | 19 | 0.0337 | 0.0552 | 0.0070 | 1.0432 | 0.0000 | 0.7674 | 3 | 0.1192 | 0.1526 | 0.1192 | 0.6184 | 0.0000 | 0.7767 | 0 | 0.0000 | 0.0000 | 0.7733 | auroc | 0.0000 | 0.0000 | 1.0000 |
