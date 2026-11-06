# Floor and real-data reference: hotel

Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this
dataset's own 1000 real training rows per seed, scored against the test split.

Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely
copied the training rows would score, so it is the baseline Gate 2 compares against.

| dataset | seed | label | rows | target_n_rules | target_wMAE | target_MAE | target_exaggeration | target_exception_retention | target_hardening_rate | target_logit_slope | heldout_n_rules | heldout_wMAE | heldout_MAE | heldout_exaggeration | heldout_exception_retention | heldout_hardening_rate | heldout_logit_slope | hard_n_rules | hard_wMAE | hard_MAE | hard_exaggeration | hard_exception_retention | hard_hardening_rate | hard_logit_slope | forbidden_rate | forbidden_real_test_rate | primary_utility | utility_metric | dcr_median | dcr_p5 | exact_copy_share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hotel | 0 | floor_and_real | 1000 | 165 | 0.0264 | 0.0350 | 0.0150 | 0.8829 | 0.0000 | 0.9657 | 132 | 0.0351 | 0.0466 | 0.0208 | 0.8634 | 0.0000 | 0.9319 | 36 | 0.0114 | 0.0189 | 0.0087 | 0.2376 | 0.4444 | 0.4644 | 0.0000 | 0.0032 | 0.7850 | auroc | 0.0000 | 0.0000 | 1.0000 |
| hotel | 1 | floor_and_real | 1000 | 222 | 0.0376 | 0.0493 | 0.0283 | 0.8808 | 0.0000 | 0.9535 | 97 | 0.0273 | 0.0340 | 0.0166 | 0.9816 | 0.0000 | 0.8442 | 28 | 0.0097 | 0.0194 | 0.0071 | 0.0000 | 0.8571 | 0.1192 | 0.0000 | 0.0043 | 0.7787 | auroc | 0.0000 | 0.0000 | 1.0000 |
| hotel | 2 | floor_and_real | 1000 | 144 | 0.0247 | 0.0348 | 0.0143 | 0.9225 | 0.0000 | 1.0054 | 89 | 0.0236 | 0.0342 | 0.0050 | 0.9629 | 0.0000 | 1.0125 | 24 | 0.0135 | 0.0345 | 0.0135 | 0.0000 | 0.8000 | 0.3219 | 0.0000 | 0.0057 | 0.7878 | auroc | 0.0000 | 0.0000 | 1.0000 |
