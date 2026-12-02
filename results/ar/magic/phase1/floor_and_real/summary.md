# Floor and real-data reference: magic

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| magic | 0 | floor_and_real | 1000 | 592 | 0.0468 | 0.0545 | 0.0231 | 0.9578 | 0.0000 | 0.8833 | 302 | 0.0537 | 0.0611 | 0.0406 | 0.8425 | 0.0000 | 0.8994 | 4 | 0.0657 | 0.0671 | 0.0657 | 0.0975 | 0.5000 | 1.7752 | 0.0000 | 0.0081 | 0.8436 | auroc | 0.0000 | 0.0000 | 1.0000 |
| magic | 1 | floor_and_real | 1000 | 363 | 0.0506 | 0.0590 | 0.0334 | 0.8693 | 0.0000 | 0.8647 | 449 | 0.0521 | 0.0597 | 0.0345 | 0.9457 | 0.0000 | 0.8793 | 5 | 0.0561 | 0.0560 | 0.0561 | 0.0000 | 1.0000 | -0.0000 | 0.0000 | 0.0095 | 0.8450 | auroc | 0.0000 | 0.0000 | 1.0000 |
| magic | 2 | floor_and_real | 1000 | 444 | 0.0439 | 0.0530 | 0.0237 | 0.8967 | 0.0000 | 1.0229 | 284 | 0.0457 | 0.0548 | 0.0338 | 0.7692 | 0.0000 | 1.1628 | 6 | 0.0541 | 0.0660 | 0.0541 | 0.0000 | 0.8333 | -3.9596 | 0.0000 | 0.0152 | 0.8462 | auroc | 0.0000 | 0.0000 | 1.0000 |
