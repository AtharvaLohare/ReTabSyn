# Floor and real-data reference: churn_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| churn_n6000 | 0 | floor_and_real | 6000 | 73 | 0.0287 | 0.0357 | 0.0105 | 1.0472 | 0.0000 | 0.7827 | 21 | 0.0266 | 0.0308 | 0.0081 | 1.0862 | 0.0000 | 0.7577 | 0 | 0.0000 | 0.0000 | 0.7856 | auroc | 0.0000 | 0.0000 | 1.0000 |
| churn_n6000 | 1 | floor_and_real | 6000 | 29 | 0.0267 | 0.0360 | 0.0184 | 0.9994 | 0.0000 | 0.7560 | 53 | 0.0372 | 0.0465 | 0.0110 | 1.0900 | 0.0000 | 0.6632 | 0 | 0.0000 | 0.0000 | 0.7896 | auroc | 0.0000 | 0.0000 | 1.0000 |
| churn_n6000 | 2 | floor_and_real | 6000 | 76 | 0.0291 | 0.0374 | 0.0025 | 1.0921 | 0.0000 | 0.7797 | 16 | 0.0409 | 0.0446 | 0.0296 | 1.0506 | 0.0000 | 0.6865 | 0 | 0.0000 | 0.0000 | 0.7881 | auroc | 0.0000 | 0.0000 | 1.0000 |
