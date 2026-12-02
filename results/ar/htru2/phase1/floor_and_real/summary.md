# Floor and real-data reference: htru2

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| htru2 | 0 | floor_and_real | 1000 | 238 | 0.0485 | 0.0662 | 0.0368 | 0.7523 | 0.0000 | 0.8883 | 217 | 0.0439 | 0.0571 | 0.0306 | 0.8410 | 0.0000 | 0.9389 | 27 | 0.0285 | 0.0463 | 0.0214 | 0.1549 | 0.3333 | 0.0504 | 0.0000 | 0.0134 | 0.9528 | auroc | 0.0000 | 0.0000 | 1.0000 |
| htru2 | 1 | floor_and_real | 1000 | 297 | 0.0467 | 0.0560 | 0.0144 | 0.9490 | 0.0000 | 0.8268 | 198 | 0.0497 | 0.0603 | 0.0232 | 0.9077 | 0.0000 | 0.8244 | 40 | 0.0167 | 0.0268 | 0.0157 | 0.0000 | 0.8462 | 0.1532 | 0.0000 | 0.0064 | 0.9529 | auroc | 0.0000 | 0.0000 | 1.0000 |
| htru2 | 2 | floor_and_real | 1000 | 284 | 0.0475 | 0.0634 | 0.0323 | 0.8192 | 0.0000 | 0.9802 | 237 | 0.0423 | 0.0562 | 0.0285 | 0.7806 | 0.0000 | 0.9254 | 78 | 0.0202 | 0.0277 | 0.0176 | 0.0000 | 0.6129 | 0.2384 | 0.0000 | 0.0034 | 0.9531 | auroc | 0.0000 | 0.0000 | 1.0000 |
