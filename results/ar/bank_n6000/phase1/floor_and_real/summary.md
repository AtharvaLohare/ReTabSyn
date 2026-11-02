# Floor and real-data reference: bank_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bank_n6000 | 0 | floor_and_real | 6000 | 285 | 0.0199 | 0.0251 | 0.0102 | 0.9135 | 0.0000 | 0.9969 | 95 | 0.0168 | 0.0211 | 0.0061 | 0.9695 | 0.0000 | 0.9691 | 23 | 0.0008 | 0.0040 | 0.0002 | 0.6172 | 0.0000 | 0.9368 | 0.0000 | 0.0013 | 0.7269 | auroc | 0.0000 | 0.0000 | 1.0000 |
| bank_n6000 | 1 | floor_and_real | 6000 | 244 | 0.0246 | 0.0296 | 0.0075 | 0.9399 | 0.0000 | 1.0095 | 132 | 0.0222 | 0.0229 | 0.0056 | 0.9058 | 0.0000 | 1.0759 | 22 | 0.0008 | 0.0056 | 0.0003 | 0.3586 | 0.0000 | 0.8793 | 0.0000 | 0.0006 | 0.7274 | auroc | 0.0000 | 0.0000 | 1.0000 |
| bank_n6000 | 2 | floor_and_real | 6000 | 258 | 0.0224 | 0.0270 | 0.0084 | 0.9182 | 0.0000 | 1.0149 | 104 | 0.0293 | 0.0326 | -0.0017 | 1.0112 | 0.0000 | 0.9276 | 38 | 0.0022 | 0.0112 | 0.0019 | 0.4263 | 0.4286 | 0.6231 | 0.0000 | 0.0011 | 0.7313 | auroc | 0.0000 | 0.0000 | 1.0000 |
