# Floor and real-data reference: census_kdd_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| census_kdd_n6000 | 0 | floor_and_real | 6000 | 241 | 0.0167 | 0.0220 | 0.0042 | 0.9728 | 0.0000 | 0.9926 | 501 | 0.0141 | 0.0191 | 0.0052 | 0.9815 | 0.0000 | 0.9789 | 35 | 0.0023 | 0.0062 | 0.0020 | 0.4943 | 0.0000 | 0.8298 | 0.0000 | 0.0076 | 0.8152 | auroc | 0.0000 | 0.0000 | 1.0000 |
| census_kdd_n6000 | 1 | floor_and_real | 6000 | 476 | 0.0167 | 0.0206 | 0.0066 | 0.9685 | 0.0000 | 1.0108 | 261 | 0.0168 | 0.0193 | 0.0062 | 0.9737 | 0.0000 | 0.9586 | 46 | 0.0039 | 0.0074 | 0.0023 | 0.3652 | 0.0000 | 0.8375 | 0.0000 | 0.0068 | 0.8102 | auroc | 0.0000 | 0.0000 | 1.0000 |
| census_kdd_n6000 | 2 | floor_and_real | 6000 | 473 | 0.0131 | 0.0192 | 0.0034 | 0.9829 | 0.0000 | 0.9951 | 219 | 0.0144 | 0.0202 | 0.0068 | 0.9478 | 0.0000 | 1.0132 | 32 | 0.0026 | 0.0040 | 0.0021 | 0.6308 | 0.0000 | 0.9316 | 0.0000 | 0.0089 | 0.8156 | auroc | 0.0000 | 0.0000 | 1.0000 |
