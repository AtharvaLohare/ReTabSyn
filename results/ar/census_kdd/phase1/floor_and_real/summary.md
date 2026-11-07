# Floor and real-data reference: census_kdd

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| census_kdd | 0 | floor_and_real | 1000 | 163 | 0.0356 | 0.0527 | 0.0195 | 0.8954 | 0.0000 | 0.8847 | 217 | 0.0293 | 0.0362 | 0.0029 | 0.9412 | 0.0000 | 0.9182 | 54 | 0.0101 | 0.0238 | 0.0096 | 0.0000 | 0.6875 | 0.4343 | 0.0000 | 0.0078 | 0.7837 | auroc | 0.0000 | 0.0000 | 1.0000 |
| census_kdd | 1 | floor_and_real | 1000 | 167 | 0.0374 | 0.0572 | 0.0337 | 0.7742 | 0.0000 | 1.0983 | 173 | 0.0353 | 0.0432 | 0.0305 | 0.7822 | 0.0000 | 1.0508 | 61 | 0.0143 | 0.0278 | 0.0143 | 0.0000 | 0.6800 | 0.4749 | 0.0000 | 0.0050 | 0.7812 | auroc | 0.0000 | 0.0000 | 1.0000 |
| census_kdd | 2 | floor_and_real | 1000 | 288 | 0.0320 | 0.0449 | 0.0255 | 0.8597 | 0.0000 | 0.9686 | 91 | 0.0327 | 0.0461 | 0.0224 | 0.9165 | 0.0000 | 0.9302 | 80 | 0.0119 | 0.0205 | 0.0113 | 0.0000 | 0.9000 | 0.3511 | 0.0000 | 0.0035 | 0.7868 | auroc | 0.0000 | 0.0000 | 1.0000 |
