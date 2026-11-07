# Floor and real-data reference: mushroom

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mushroom | 0 | floor_and_real | 1000 | 952 | 0.0321 | 0.0411 | 0.0105 | 0.9722 | 0.0000 | 0.9104 | 748 | 0.0356 | 0.0436 | 0.0145 | 0.9251 | 0.0000 | 0.9917 | 1511 | 0.0016 | 0.0016 | 0.0013 | 0.0000 | 0.6585 | 0.6003 | 0.0000 | 0.0018 | 0.9981 | auroc | 0.0000 | 0.0000 | 1.0000 |
| mushroom | 1 | floor_and_real | 1000 | 861 | 0.0376 | 0.0487 | 0.0214 | 0.8712 | 0.0000 | 0.9232 | 816 | 0.0337 | 0.0428 | 0.0200 | 0.8571 | 0.0000 | 1.0154 | 1453 | 0.0019 | 0.0023 | 0.0016 | 0.0000 | 0.6279 | 0.4142 | 0.0000 | 0.0031 | 0.9763 | auroc | 0.0000 | 0.0000 | 1.0000 |
| mushroom | 2 | floor_and_real | 1000 | 988 | 0.0309 | 0.0407 | 0.0162 | 0.9166 | 0.0000 | 0.9471 | 729 | 0.0330 | 0.0436 | 0.0167 | 0.9997 | 0.0000 | 0.8780 | 1474 | 0.0014 | 0.0014 | 0.0006 | 0.0000 | 0.8214 | 0.6713 | 0.0000 | 0.0012 | 0.9975 | auroc | 0.0000 | 0.0000 | 1.0000 |
