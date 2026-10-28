# C tuning grid: adult

Seed 0 only (§10.9). The grid was approved once by the user
(S74) and is the same for every dataset; it lives in `configs/ar/phase2.yaml`.

**Selection rule.** Lowest target-rule wMAE against the 1,000-row targets t_k,
measured on a fresh model-setting sample, among the points whose primary utility
(S58) is no more than 0.01 below B's. Both
numbers are measured without the test split and without the held-out rules
(§10.7 step 4): the utility is trained on the synthetic table and tested on the
1,000 real training rows, and the wMAE's truth and weights both come from those
same rows.

This training-side wMAE is **not** the §7.1 wMAE (which is scored against the test
split), so the two must not be compared with each other.

## B, measured the same way

| table | rows | target wMAE (training-side) | utility on train rows |
|---|---|---|---|
| /u/student/2023/es23btech11010/ReTabSyn/runs/adult/phase1/s0/samples/B_model/samples.csv | 10000 | 0.1353 | 0.8540 |

## Grid

| point | learning rate | epochs | batch | pairs | loss first | loss last | rows sampled | target wMAE (training-side) | utility on train rows | utility drop vs B | passes guard | selected |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lr1e-05_ep1_bs16 | 0.0000 | 1 | 16 | 12000 | 0.7066 | 0.6727 | 10000 | 0.0733 | 0.8622 | -0.0081 | True | False |
| lr1e-05_ep3_bs16 | 0.0000 | 3 | 16 | 12000 | 0.7067 | 0.6286 | 10000 | 0.0733 | 0.8591 | -0.0050 | True | False |
| lr3e-05_ep1_bs16 | 0.0000 | 1 | 16 | 12000 | 0.9292 | 0.9049 | 10000 | 0.0534 | 0.8567 | -0.0027 | True | True |
| lr3e-05_ep3_bs16 | 0.0000 | 3 | 16 | 12000 | 0.9302 | 0.6967 | 10000 | 0.0705 | 0.8494 | 0.0046 | True | False |

## Selected

- **lr3e-05_ep1_bs16**: {"learning_rate": 3e-05, "epochs": 1, "batch_size": 16}
- eligible points: 4 of 4

