# Floor and real-data reference: hotel_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hotel_n6000 | 0 | floor_and_real | 6000 | 359 | 0.0126 | 0.0166 | 0.0030 | 0.9753 | 0.0000 | 0.9834 | 394 | 0.0165 | 0.0202 | 0.0085 | 0.9480 | 0.0000 | 0.9967 | 25 | 0.0043 | 0.0088 | 0.0027 | 0.3697 | 0.3333 | 0.5724 | 0.0000 | 0.0027 | 0.8395 | auroc | 0.0000 | 0.0000 | 1.0000 |
| hotel_n6000 | 1 | floor_and_real | 6000 | 400 | 0.0147 | 0.0186 | 0.0067 | 0.9591 | 0.0000 | 0.9784 | 389 | 0.0147 | 0.0188 | 0.0032 | 0.9768 | 0.0000 | 0.9928 | 27 | 0.0037 | 0.0079 | 0.0018 | 0.2293 | 0.5000 | 0.6719 | 0.0000 | 0.0022 | 0.8410 | auroc | 0.0000 | 0.0000 | 1.0000 |
| hotel_n6000 | 2 | floor_and_real | 6000 | 536 | 0.0142 | 0.0186 | 0.0061 | 0.9727 | 0.0000 | 0.9867 | 266 | 0.0143 | 0.0197 | 0.0107 | 0.9006 | 0.0000 | 1.0498 | 38 | 0.0051 | 0.0088 | 0.0042 | 0.4393 | 0.2857 | 0.6369 | 0.0000 | 0.0047 | 0.8374 | auroc | 0.0000 | 0.0000 | 1.0000 |
