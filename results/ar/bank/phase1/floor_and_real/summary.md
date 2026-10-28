# Floor and real-data reference: bank

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bank | 0 | floor_and_real | 1000 | 88 | 0.0392 | 0.0474 | 0.0123 | 1.0201 | 0.0000 | 0.8693 | 63 | 0.0679 | 0.0833 | 0.0618 | 0.5951 | 0.0000 | 0.9992 | 10 | 0.0008 | 0.0094 | 0.0008 | 0.0000 | 1.0000 | 0.5389 | 0.0000 | 0.0050 | 0.7109 | auroc | 0.0000 | 0.0000 | 1.0000 |
| bank | 1 | floor_and_real | 1000 | 77 | 0.0633 | 0.0758 | 0.0279 | 0.7027 | 0.0000 | 0.9049 | 61 | 0.0645 | 0.0769 | 0.0152 | 0.9008 | 0.0000 | 1.0249 | 17 | 0.0035 | 0.0225 | 0.0035 | 0.0900 | 0.8750 | 0.3196 | 0.0000 | 0.0052 | 0.7064 | auroc | 0.0000 | 0.0000 | 1.0000 |
| bank | 2 | floor_and_real | 1000 | 85 | 0.0388 | 0.0461 | 0.0262 | 0.8019 | 0.0000 | 1.1186 | 57 | 0.0430 | 0.0521 | 0.0123 | 1.0504 | 0.0000 | 0.8790 | 18 | 0.0034 | 0.0285 | 0.0032 | 0.0000 | 1.0000 | 0.3228 | 0.0000 | 0.0180 | 0.7039 | auroc | 0.0000 | 0.0000 | 1.0000 |
