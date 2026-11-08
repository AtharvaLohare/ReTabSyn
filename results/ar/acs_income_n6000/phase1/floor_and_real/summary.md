# Floor and real-data reference: acs_income_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acs_income_n6000 | 0 | floor_and_real | 6000 | 86 | 0.0154 | 0.0194 | 0.0008 | 0.9825 | 0.0000 | 0.9670 | 18 | 0.0126 | 0.0148 | -0.0037 | 1.0080 | 0.0000 | 0.9887 | 1 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0008 | 0.7733 | auroc | 0.0000 | 0.0000 | 1.0000 |
| acs_income_n6000 | 1 | floor_and_real | 6000 | 59 | 0.0189 | 0.0238 | 0.0159 | 0.9662 | 0.0000 | 0.9862 | 43 | 0.0113 | 0.0151 | 0.0092 | 0.9528 | 0.0000 | 1.0114 | 1 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0003 | 0.7724 | auroc | 0.0000 | 0.0000 | 1.0000 |
| acs_income_n6000 | 2 | floor_and_real | 6000 | 92 | 0.0159 | 0.0189 | 0.0031 | 0.9729 | 0.0000 | 1.0318 | 21 | 0.0157 | 0.0225 | 0.0028 | 0.9686 | 0.0000 | 0.9803 | 1 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0016 | 0.7827 | auroc | 0.0000 | 0.0000 | 1.0000 |
