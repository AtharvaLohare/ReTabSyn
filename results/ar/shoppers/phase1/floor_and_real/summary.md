# Floor and real-data reference: shoppers

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| shoppers | 0 | floor_and_real | 1000 | 206 | 0.0406 | 0.0564 | 0.0239 | 0.8664 | 0.0000 | 0.8681 | 161 | 0.0419 | 0.0569 | 0.0200 | 0.8824 | 0.0000 | 0.9853 | 42 | 0.0086 | 0.0205 | 0.0066 | 0.0000 | 0.9231 | 0.5546 | 0.0000 | 0.0105 | 0.8127 | auroc | 0.0000 | 0.0000 | 1.0000 |
| shoppers | 1 | floor_and_real | 1000 | 209 | 0.0390 | 0.0539 | 0.0076 | 0.9182 | 0.0000 | 0.9145 | 182 | 0.0426 | 0.0567 | 0.0039 | 0.9553 | 0.0000 | 1.0012 | 29 | 0.0088 | 0.0222 | 0.0074 | 0.0000 | 0.7500 | 0.5119 | 0.0000 | 0.0032 | 0.8308 | auroc | 0.0000 | 0.0000 | 1.0000 |
