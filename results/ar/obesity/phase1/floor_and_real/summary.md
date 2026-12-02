# Floor and real-data reference: obesity

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| obesity | 0 | floor_and_real | 1000 | 264 | 0.0722 | 0.0874 | 0.0407 | 0.9697 | 0.0000 | 0.4904 | 327 | 0.0647 | 0.0799 | 0.0174 | 1.1040 | 0.0000 | 0.4662 | 63 | 0.0086 | 0.0080 | 0.0049 | 0.1790 | 0.6667 | 0.3831 | 0.0000 | 0.0024 | 0.9625 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| obesity | 1 | floor_and_real | 1000 | 268 | 0.0616 | 0.0741 | 0.0416 | 0.8687 | 0.0000 | 0.5528 | 349 | 0.0674 | 0.0836 | 0.0320 | 0.9478 | 0.0000 | 0.5322 | 77 | 0.0095 | 0.0117 | 0.0064 | 0.2256 | 0.4545 | 0.4261 | 0.0000 | 0.0024 | 0.9689 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| obesity | 2 | floor_and_real | 1000 | 431 | 0.0684 | 0.0871 | 0.0302 | 0.9277 | 0.0000 | 0.4970 | 120 | 0.0863 | 0.0948 | 0.0718 | 0.8426 | 0.0000 | 0.6972 | 75 | 0.0148 | 0.0205 | 0.0116 | 0.1842 | 0.5625 | 0.3076 | 0.0000 | 0.0024 | 0.9641 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
