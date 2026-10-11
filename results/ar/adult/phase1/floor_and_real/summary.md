# Floor and real-data reference: adult

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult | 0 | floor_and_real | 1000 | 67 | 0.0295 | 0.0458 | 0.0119 | 1.0152 | 0.0000 | 0.8802 | 41 | 0.0292 | 0.0475 | 0.0220 | 0.9238 | 0.0000 | 0.9557 | 10 | 0.0074 | 0.0248 | 0.0051 | 0.0000 | 0.7500 | 0.5538 | 0.0000 | 0.0063 | 0.8133 | auroc | 0.0000 | 0.0000 | 1.0000 |
| adult | 1 | floor_and_real | 1000 | 88 | 0.0348 | 0.0419 | 0.0160 | 0.9296 | 0.0000 | 1.0420 | 41 | 0.0409 | 0.0550 | 0.0270 | 0.9852 | 0.0000 | 0.7938 | 6 | 0.0032 | 0.0120 | 0.0017 | 0.1986 | 0.5000 | 0.7906 | 0.0000 | 0.0029 | 0.8174 | auroc | 0.0000 | 0.0000 | 1.0000 |
| adult | 2 | floor_and_real | 1000 | 97 | 0.0393 | 0.0531 | 0.0109 | 0.8968 | 0.0000 | 1.0773 | 23 | 0.0514 | 0.0776 | 0.0433 | 0.8040 | 0.0000 | 0.9728 | 11 | 0.0088 | 0.0321 | 0.0083 | 0.2729 | 0.2500 | 0.6810 | 0.0000 | 0.0004 | 0.8228 | auroc | 0.0000 | 0.0000 | 1.0000 |
