# Floor and real-data reference: credit_default_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| credit_default_n6000 | 0 | floor_and_real | 6000 | 515 | 0.0204 | 0.0262 | 0.0085 | 0.9644 | 0.0000 | 0.9829 | 276 | 0.0220 | 0.0272 | -0.0002 | 0.9774 | 0.0000 | 0.9915 | 18 | 0.0032 | 0.0041 | -0.0021 | - | - | 1.0107 | 0.0000 | 0.0007 | 0.7155 | auroc | 0.0000 | 0.0000 | 1.0000 |
| credit_default_n6000 | 1 | floor_and_real | 6000 | 473 | 0.0193 | 0.0243 | -0.0043 | 1.0286 | 0.0000 | 0.9576 | 349 | 0.0161 | 0.0219 | 0.0056 | 0.9598 | 0.0000 | 0.9855 | 18 | 0.0056 | 0.0080 | -0.0003 | 0.1404 | 1.0000 | 0.8985 | 0.0000 | 0.0000 | 0.7130 | auroc | 0.0000 | 0.0000 | 1.0000 |
| credit_default_n6000 | 2 | floor_and_real | 6000 | 375 | 0.0220 | 0.0282 | 0.0092 | 0.9313 | 0.0000 | 1.0282 | 377 | 0.0179 | 0.0242 | 0.0107 | 0.9505 | 0.0000 | 0.9893 | 21 | 0.0032 | 0.0042 | 0.0020 | - | - | 0.8548 | 0.0000 | 0.0000 | 0.7180 | auroc | 0.0000 | 0.0000 | 1.0000 |
