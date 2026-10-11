# Floor and real-data reference: BRFSS

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BRFSS | 0 | floor_and_real | 1000 | 7 | 0.0408 | 0.0568 | 0.0357 | 0.7132 | 0.0000 | 1.1229 | 13 | 0.0285 | 0.0506 | 0.0091 | 0.9399 | 0.0000 | 0.9561 | 0 | 0.0000 | 0.0022 | 0.7209 | auroc | 0.0000 | 0.0000 | 1.0000 |
| BRFSS | 1 | floor_and_real | 1000 | 24 | 0.0246 | 0.0545 | -0.0010 | 0.9516 | 0.0000 | 0.9191 | 8 | 0.0812 | 0.0987 | 0.0812 | - | - | 0.2561 | 0 | 0.0000 | 0.0050 | 0.7226 | auroc | 0.0000 | 0.0000 | 1.0000 |
| BRFSS | 2 | floor_and_real | 1000 | 19 | 0.0343 | 0.0406 | 0.0325 | 0.8842 | 0.0000 | 0.9157 | 8 | 0.1043 | 0.1101 | 0.1043 | - | - | 1.0358 | 0 | - | - | 0.7084 | auroc | 0.0000 | 0.0000 | 1.0000 |
