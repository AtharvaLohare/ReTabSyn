# Floor and real-data reference: acs_income

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acs_income | 0 | floor_and_real | 1000 | 34 | 0.0491 | 0.0552 | 0.0167 | 0.7984 | 0.0000 | 0.9315 | 10 | 0.0477 | 0.0624 | 0.0466 | 0.8794 | 0.0000 | 0.8787 | 1 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0000 | 0.7540 | auroc | 0.0000 | 0.0000 | 1.0000 |
| acs_income | 1 | floor_and_real | 1000 | 20 | 0.0260 | 0.0375 | 0.0215 | 0.9864 | 0.0000 | 0.9981 | 20 | 0.0301 | 0.0346 | 0.0260 | 0.9104 | 0.0000 | 0.9839 | 4 | 0.0235 | 0.0602 | 0.0235 | 0.0000 | 1.0000 | -0.0000 | 0.0000 | 0.0000 | 0.7559 | auroc | 0.0000 | 0.0000 | 1.0000 |
| acs_income | 2 | floor_and_real | 1000 | 21 | 0.0229 | 0.0293 | 0.0171 | 0.8937 | 0.0000 | 1.0309 | 14 | 0.0469 | 0.0415 | 0.0460 | 0.8335 | 0.0000 | 1.1622 | 1 | 0.0000 | 0.0000 | 0.0000 | - | - | 0.9795 | 0.0000 | 0.0015 | 0.7578 | auroc | 0.0000 | 0.0000 | 1.0000 |
