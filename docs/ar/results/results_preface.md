## The short answer

**Yes: on both datasets, ReTabSyn's DPO (B) breaks the association rules, and our training-time
calibration (C, joint version) repairs about half of that damage without giving up utility.** All
numbers below are **ACTUAL** (real runs on the cluster), three seeds each, and every one is read from
the file named next to its table.

The story in four steps (means over seeds, model setting; wMAE = weighted mean absolute error of rule
confidence against the real test split, lower is better):

| step | Adult target-rule wMAE | Bank target-rule wMAE | what it shows |
|---|---:|---:|---|
| real training rows (the floor) | 0.035 | 0.047 | the best any table built from 1,000 rows can be expected to do |
| A: GReaT fine-tune, no DPO | 0.043 | 0.046 | the base model keeps rule confidences right |
| B: ReTabSyn DPO | 0.127 | 0.144 | **DPO breaks them: 3-4x the floor**; it hardens 16% / 27% of soft rules into near-certain ones |
| **C: joint calibration DPO** | **0.076** | **0.094** | **repairs 52% / 55% of B's gap to the floor**; hardening falls to 8% / 11% |

The across-datasets table and the full per-seed tables follow.

## What C does, in one paragraph

C starts from B and keeps training it with DPO, with frozen B as the reference. Its preference pairs
come from B's own samples. We weight each of B's 30,000 sampled rows so that the weighted table matches
the rule confidences of the 1,000 real training rows (raking, as in D3). Each pair is then two whole rows
that start with the same prompt, with the higher-weight row preferred. At the DPO optimum the model
generates D3's corrected distribution directly. The first version of C used pairs that differ in a
single value. It did nothing (it closes −2% of the gap on Adult) because a single-value pair cannot change
how many rows of each kind the model writes, and that composition is where most of B's error sits.

## Evidence that the repair is real

- **Three seeds, two datasets, same direction every time.** Target-rule gap closed per seed is
  69% / 51% / 37% on Adult and 39% / 78% / 49% on Bank. The tuning picked the same setting on both
  (learning rate 3e-5, 1 epoch), using only the training side.
- **Coin-flip control (Adult, `results/ar/adult/diagnostic/cjoint/tuned_coinflip_control.json`).**
  We used the same 12,000 pairs and the same training, but chose the preferred row by a fair coin. That
  closes 12% of the target gap and 10% of the held-out gap, against 54% and 44% for the real pairs
  (`docs/ar/status.md` §2.23). So about 42 and 34 points come from the calibration itself, and a smaller
  part comes from training B further on its own rows at all.
- **The first version of C (single-value pairs) closes −2% / 5%** (target / held-out) on Adult. Not
  every DPO run on B's rows helps; the pair design matters.

## Where it falls short (say this too)

- **D3, the post-hoc resampling baseline, is closer to the floor on target rules** (99% / 96% of the gap
  closed). But D3 is not a model. It needs B to generate 30,000 rows and then reuses them: 25-36% of its
  rows are duplicates, and only 4-18% of the pool effectively counts (cost tables below). C generates
  10,000 fresh rows directly and has the lowest parse-failure rate of any model (2.1% Adult, 1.0% Bank,
  against B's 10.0% and 2.3%).
- **Held-out rules (rules C never saw):** C closes 39% of B's gap on Adult but only 6% on Bank. On Bank,
  D3 does no better (4%), even though it matches every target rule. So on Bank, fixing the target rules
  does not carry over to the other rules, whichever method you use.
- **What C leaves is still in DPO's direction.** C's associations are still too strong on average
  (target-rule exaggeration +0.062 Adult / +0.079 Bank, against B's +0.074 / +0.111 and the floor's
  +0.013 / +0.022). C also keeps only part of the real exceptions: its exception retention is
  0.592 / 0.406, against B's 0.510 / 0.236 and the floor's 0.947 / 0.842.
- **Utility:** on Adult, C keeps about half of the small AUROC gain DPO brought (A 0.802, B 0.826,
  C 0.814). On Bank all three are within 0.02 (0.664 / 0.681 / 0.676).
- **Seed spread is wide** (37-78% closed), and the coin-flip control has been run on Adult only.
- **Gate notes:** Gate 2 and the go/no-go read STOP on both datasets because of preconditions: B's
  parse-failure rate on Adult, A's on Bank, and D2's tables being too short on both. They are reported
  under each dataset and did not stop any stage (the standing rule since 2026-10-28).
- D2 (rejection sampling) keeps only 62-233 of the 10,000 rows wanted, so its wMAE is measured on tiny
  tables. Treat it as "not usable at this cost" rather than as a comparison point.
