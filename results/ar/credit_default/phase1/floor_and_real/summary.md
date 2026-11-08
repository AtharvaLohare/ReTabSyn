# Floor and real-data reference: credit_default

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| credit_default | 0 | floor_and_real | 1000 | 471 | 0.0399 | 0.0517 | 0.0079 | 0.9563 | 0.0000 | 1.0138 | 189 | 0.0295 | 0.0397 | 0.0032 | 0.9079 | 0.0000 | 1.0349 | 21 | 0.0182 | 0.0260 | 0.0158 | 0.0000 | 0.5714 | 0.4136 | 0.0000 | 0.0008 | 0.6928 | auroc | 0.0000 | 0.0000 | 1.0000 |
| credit_default | 1 | floor_and_real | 1000 | 294 | 0.0332 | 0.0456 | 0.0041 | 0.9697 | 0.0000 | 0.9405 | 494 | 0.0290 | 0.0412 | 0.0030 | 0.9594 | 0.0000 | 0.9591 | 20 | 0.0094 | 0.0170 | 0.0032 | 0.0000 | 0.6667 | 0.4714 | 0.0000 | 0.0017 | 0.7028 | auroc | 0.0000 | 0.0000 | 1.0000 |
| credit_default | 2 | floor_and_real | 1000 | 455 | 0.0325 | 0.0436 | 0.0217 | 0.8393 | 0.0000 | 1.0158 | 227 | 0.0365 | 0.0484 | 0.0321 | 0.8320 | 0.0000 | 0.9729 | 18 | 0.0213 | 0.0295 | 0.0213 | 0.0000 | 0.6000 | 0.3799 | 0.0000 | 0.0037 | 0.7041 | auroc | 0.0000 | 0.0000 | 1.0000 |
