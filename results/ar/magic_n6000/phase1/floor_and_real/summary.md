# Floor and real-data reference: magic_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| magic_n6000 | 0 | floor_and_real | 6000 | 637 | 0.0270 | 0.0302 | -0.0020 | 1.0371 | 0.0000 | 0.9612 | 287 | 0.0288 | 0.0317 | 0.0141 | 0.9990 | 0.0000 | 0.9069 | 0 | 0.0000 | 0.0021 | 0.8644 | auroc | 0.0000 | 0.0000 | 1.0000 | - | - | - | - | - | - |
| magic_n6000 | 1 | floor_and_real | 6000 | 461 | 0.0270 | 0.0295 | 0.0121 | 0.9652 | 0.0000 | 0.9611 | 569 | 0.0293 | 0.0326 | 0.0065 | 1.0383 | 0.0000 | 0.9092 | 1 | 0.0000 | 0.0021 | 0.8597 | auroc | 0.0000 | 0.0000 | 1.0000 | 0.0603 | 0.0603 | 0.0603 | 0.2070 | 0.0000 | 1.4273 |
| magic_n6000 | 2 | floor_and_real | 6000 | 546 | 0.0247 | 0.0274 | 0.0052 | 1.0094 | 0.0000 | 0.9690 | 355 | 0.0252 | 0.0279 | 0.0156 | 0.9693 | 0.0000 | 0.9855 | 0 | 0.0000 | 0.0005 | 0.8600 | auroc | 0.0000 | 0.0000 | 1.0000 | - | - | - | - | - | - |
