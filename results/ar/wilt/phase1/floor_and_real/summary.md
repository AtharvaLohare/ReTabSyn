# Floor and real-data reference: wilt

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wilt | 0 | floor_and_real | 1000 | 68 | 0.0475 | 0.0622 | 0.0202 | 0.9982 | 0.0000 | 0.7851 | 19 | 0.0604 | 0.0651 | 0.0135 | 1.3889 | 0.0000 | 0.6533 | 2 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0021 | 0.9251 | auroc | 0.0000 | 0.0000 | 1.0000 |
| wilt | 1 | floor_and_real | 1000 | 52 | 0.0645 | 0.0803 | 0.0313 | 0.9750 | 0.0000 | 0.6807 | 35 | 0.0678 | 0.0877 | 0.0446 | 0.8226 | 0.0000 | 0.4770 | 2 | 0.0308 | 0.0256 | 0.0308 | 0.0000 | 1.0000 | -0.0000 | 0.0000 | 0.0093 | 0.9122 | auroc | 0.0000 | 0.0000 | 1.0000 |
| wilt | 2 | floor_and_real | 1000 | 35 | 0.0633 | 0.0800 | 0.0413 | 1.0980 | 0.0000 | 0.7543 | 59 | 0.0624 | 0.0820 | 0.0317 | 1.0100 | 0.0000 | 0.7038 | 2 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0031 | 0.9247 | auroc | 0.0000 | 0.0000 | 1.0000 |
