# Floor and real-data reference: htru2_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| htru2_n6000 | 0 | floor_and_real | 6000 | 228 | 0.0242 | 0.0324 | 0.0031 | 0.9645 | 0.0000 | 0.9569 | 200 | 0.0225 | 0.0293 | 0.0036 | 0.9842 | 0.0000 | 0.9510 | 30 | 0.0066 | 0.0077 | 0.0030 | 0.5295 | 0.0000 | 0.5830 | 0.0000 | 0.0000 | 0.9581 | auroc | 0.0000 | 0.0000 | 1.0000 |
| htru2_n6000 | 1 | floor_and_real | 6000 | 298 | 0.0237 | 0.0292 | -0.0015 | 1.0003 | 0.0000 | 0.9259 | 170 | 0.0299 | 0.0363 | 0.0162 | 0.9264 | 0.0000 | 0.8902 | 46 | 0.0103 | 0.0117 | 0.0089 | 0.3484 | 0.2000 | 0.5347 | 0.0000 | 0.0003 | 0.9598 | auroc | 0.0000 | 0.0000 | 1.0000 |
| htru2_n6000 | 2 | floor_and_real | 6000 | 256 | 0.0257 | 0.0325 | 0.0031 | 0.9592 | 0.0000 | 0.9614 | 192 | 0.0189 | 0.0241 | -0.0022 | 0.9979 | 0.0000 | 0.9165 | 38 | 0.0070 | 0.0085 | 0.0034 | 0.3616 | 0.0000 | 0.6205 | 0.0000 | 0.0000 | 0.9596 | auroc | 0.0000 | 0.0000 | 1.0000 |
