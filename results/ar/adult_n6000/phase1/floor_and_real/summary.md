# Floor and real-data reference: adult_n6000

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 6000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_n6000 | 0 | floor_and_real | 6000 | 151 | 0.0213 | 0.0257 | 0.0143 | 0.9218 | 0.0000 | 1.0002 | 92 | 0.0183 | 0.0222 | 0.0080 | 0.9171 | 0.0000 | 1.0421 | 10 | 0.0017 | 0.0087 | 0.0004 | 0.3670 | 0.5000 | 0.9609 | 0.0000 | 0.0017 | 0.8432 | auroc | 0.0000 | 0.0000 | 1.0000 |
| adult_n6000 | 1 | floor_and_real | 6000 | 89 | 0.0204 | 0.0257 | 0.0143 | 0.9832 | 0.0000 | 1.0016 | 150 | 0.0193 | 0.0242 | 0.0101 | 0.8903 | 0.0000 | 1.0154 | 6 | 0.0008 | 0.0027 | -0.0005 | - | - | 1.0324 | 0.0000 | 0.0015 | 0.8283 | auroc | 0.0000 | 0.0000 | 1.0000 |
| adult_n6000 | 2 | floor_and_real | 6000 | 229 | 0.0198 | 0.0253 | 0.0080 | 0.9619 | 0.0000 | 1.0182 | 23 | 0.0229 | 0.0251 | 0.0199 | 0.8225 | 0.0000 | 0.9801 | 9 | 0.0020 | 0.0042 | 0.0005 | - | - | 0.8462 | 0.0000 | 0.0013 | 0.8404 | auroc | 0.0000 | 0.0000 | 1.0000 |
