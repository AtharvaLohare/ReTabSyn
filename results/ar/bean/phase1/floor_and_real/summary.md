# Floor and real-data reference: bean

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bean | 0 | floor_and_real | 1000 | 1354 | 0.0440 | 0.0507 | 0.0142 | 0.9373 | 0.0000 | 0.8619 | 761 | 0.0480 | 0.0534 | 0.0209 | 0.8997 | 0.0000 | 0.8624 | 864 | 0.0124 | 0.0147 | 0.0107 | 0.0000 | 0.7703 | 0.2651 | 0.0000 | 0.0253 | 0.9819 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| bean | 1 | floor_and_real | 1000 | 1221 | 0.0496 | 0.0548 | 0.0143 | 1.0359 | 0.0000 | 0.8039 | 823 | 0.0509 | 0.0574 | 0.0258 | 0.9576 | 0.0000 | 0.7933 | 811 | 0.0129 | 0.0166 | 0.0118 | 0.0000 | 0.8392 | 0.2560 | 0.0000 | 0.0305 | 0.9827 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
| bean | 2 | floor_and_real | 1000 | 1344 | 0.0453 | 0.0513 | 0.0129 | 0.9647 | 0.0000 | 0.8120 | 765 | 0.0429 | 0.0503 | 0.0198 | 0.8995 | 0.0000 | 0.8324 | 844 | 0.0099 | 0.0115 | 0.0084 | 0.0000 | 0.7680 | 0.2603 | 0.0000 | 0.0184 | 0.9819 | macro_ovr_auroc | 0.0000 | 0.0000 | 1.0000 |
