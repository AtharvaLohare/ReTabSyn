# Status, evidence and decision log

Last updated: 2026-12-13 (later). **Branch `exp/ar-paperexp` (from `exp/ar-v2` at `14d38a6`): the job scripts are adapted to the post-maintenance SLURM, and nothing has been submitted.** GPU jobs go to `dgxv100`, CPU jobs to `p100-standalone` with `--gres=gpu:0`; every script states `--ntasks`, `--cpus-per-task`, `--mem`, `--gres` and `--time`. Because of the new two-jobs-per-user limit, the launchers now queue steps in `runs/_chain/` and submit them one at a time (`slurm/ar/chain_lib.sh`, `slurm/ar/chain.sh`). Light CPU work goes through the new `slurm/ar/cpu_task.sbatch`, since the login node may no longer run computation. The `--mem` values are PROPOSED and still to be confirmed with the user, together with the rest of the job specs for the next round. Verified offline only (fake `sbatch`/`squeue`): `tests/test_chain.py` (11 tests), and dry runs of `run_phase1.sh`/`run_phase2.sh --abc-only` on churn. Next: the user finalises the job specs; no job runs before that.

Last updated: 2026-12-13. **The paper-datasets round (12 settings, A/B/C) is unfinished and nothing is running.** A and B are fully scored for 9 settings; shoppers has seeds 0–1 only, and bean_n6000 and shoppers_n6000 have nothing yet, and C only for churn seed 0 (`docs/ar/results/results_paper_datasets.md`). The Dec 3 maintenance rebuilt SLURM: partition `cse-ai-gpu-all` is gone (new: `dgxv100`, `dgxp100`, `p100-standalone`, `all-nodes`), the queue and job history were wiped, and every `slurm/ar/*.sbatch` still names the old partition. Disk cleaned (115 GB free), docs regrouped (`docs/ar/README.md` maps them), and the long Oct 12 – Dec 3 Claude Code thread condensed into `docs/ar/notes/history.md` and `docs/ar/notes/explanations.md`. Next: the user gives the specs for the next round; the partition choice is theirs.

Last updated: 2026-11-09. **All twelve settings are done (§2.44): six datasets (adult, bank, hotel, acs_income, census_kdd, credit_default) × {1,000 + SMOTE, 6,000 real rows}, each with C on all rules and "C, 20 rules".** "C, 20 rules" closes 25-74% of B's gap on target rules, above zero on every seed; C with all rules ranges from −25% to 71%. Next: the user decides whether credit_default stays.

Last updated: 2026-11-03. **v2 complete on Adult and Bank (§2.34, §2.35, `docs/ar/results_v2.md`): with 6,000 real rows and no SMOTE, DPO still breaks the rules (B 5× / 7× the floor); C closes 33% / 16% of the gap, C_top20 43% / 26%.** Original results are unchanged under tag `results-v1-adult-bank`. Next: the user decides.

Last updated: 2026-10-25. **The first real run is done: Adult Phase 1, seed 0, ACTUAL.** Gate 2's verdict is `STOP: precondition failed` -- B's two tables have parse-failure rates of 0.8005 and 0.6343, far above the 5% limit (S55), so §9.1 forbids interpreting the calibration comparison. B5 is complete; the run exposed four bugs in our own code, all fixed with tests. pytest 523. **Q16 settled and acted on 2026-10-26: the `", "` junction flag is in, B was retrained, and the parse-failure rate fell from 0.8005 to 0.0707 (§2.13). Gate 2 still reads `STOP: precondition failed`, now on one table and by a small margin, for a different reason: ReTabSyn's DPO degrades the high-entropy and point-mass numeric columns (`capital-loss` 0.980 → 0.617, `fnlwgt` 0.429 → 0.318), which is a finding, not a bug. Next is the user's call.** pytest 534.
Update this file at the end of every Claude Code session: the snapshot, the checklist and the decision log.

## 1. Snapshot

| Item | State |
|---|---|
| Branch | `exp/ar-mining` = `main` (`59f4898`) + the `.gitignore`, handoff, B1, B2, B3 and B4 commits. Two vanilla `.py` files now differ from `main`, by the protocol §5.2 flags and nothing else (§2.8): `git diff --name-only main..HEAD -- '*.py'` lists `pretrain.py`, `DPOFeatureAndTarget.py` and `reference/ar/*.py`. `DPOUtils.py`, `feature_correlation.py` and `smote.py` are untouched |
| Experiment code in the repo | B4 built: `assoc/` (paths, cards, runs, data, prepare_data, env_check, config, itemize, rules, mine_rules, metrics, baselines, augment, profile, vanilla, train, sample, utility, privacy, score, gate2, b3_checks, **lever_check, posthoc, calibrate, tune, gonogo, b4_checks**), `configs/ar/{rules.yaml,phase2.yaml}`, four cards in `configs/ar/datasets/` (adult, diabetes_UCI, BRFSS CONFIRMED; wilt DRAFT), `slurm/ar/` (`common.sh`, `pipeline.sh`, `run_phase1.sh`, `run_phase2.sh`, twelve pipeline job scripts, the env and B3/B4 check scripts), `tests/` (515 tests). Phase 1, Phase 2 and both batch pipelines are implemented; `assoc/{plan,b5_checks}.py` and `configs/ar/phase2_smoke.yaml` are the B5 additions |
| Handoff files | `CLAUDE.md`, `docs/ar/*` (including `datasets.md`), `reference/ar/*` |
| Datasets | The code must be general to all datasets (user, 2026-10-11): everything dataset-specific lives in dataset cards (`datasets.md`, protocol §13). Chosen for this build (user, 2026-10-11): `adult` (reference), `diabetes_UCI` and `BRFSS` (study), plus `wilt` as a pipeline check only. Cards CONFIRMED on disk for `adult`, `diabetes_UCI` and `BRFSS` (2026-10-12); `wilt` stays DRAFT by decision. **Runnable set after Gate 1: `adult` only** (Q13, option (a)) |
| Model runs (A, B, C) | **A and B: ACTUAL on Adult, all three seeds** (Phase 1 complete 2026-10-26, §2.15). B is trained at 16 x 4 with the §5.2 separator flag. **C: running** as Phase 2 seed 0 on the `--exploratory` path, jobs 43048-43056, EXPLORATORY and not a §11 verdict. Superseded B archives kept on disk: `B_quirk1` (the published-DPO code, 0.80 parse failure) and `B_sep_bs32` (32 x 2). Earlier GPU work was the environment check and the B3/B4 checks (SMOKE), jobs 41144, 41146, 41262, `runs/env_check/` |
| Rule pipeline on real Adult data | Ported to `assoc/` and reproduced on the cluster for seeds 0–2: every §4.8 count and every §2.1 seed-0 check is exact (§2.7). The REFERENCE numbers (Claude web sandbox) are unchanged |
| Current phase | **Adult Phase 1 complete on three seeds (2026-10-26, §2.15); Phase 2 (C) running on the exploratory path.** Gate 2 recomputed over seeds 0-2 in one pass: `STOP: precondition failed` (`docs/ar/adult/gate2.md`, `results/ar/adult/gate2.json`) -- all six B arms breach S55's 0.05 parse ceiling (0.0521-0.1454). The threshold is pre-registered and does not move. The result Phase 1 was built to measure is three for three regardless: target-rule wMAE floor 0.0295/0.0348/0.0393, A 0.0357/0.0497/0.0450, B 0.1464/0.1377/0.0981; A hardens 0.000 of the rules on every seed while B hardens 0.147/0.244/0.091. The objection that the discarded rows cause this is tested and rejected (`results/ar/adult/discard_bias_check.json`, §2.15): wMAE's Spearman against the discard rate is -0.03, against hardening +0.83. C is queued under `--exploratory` because Gate 2 is not GO; every output is labelled EXPLORATORY. A prediction is recorded in §2.15 **before** C's results exist: the lever check passed at mix share 0.4624 (threshold 0.50), but pairs on the consequent cannot move a mix term, so C can close at most ~53.8% of B's weighted gap. Earlier history: §2.11-§2.14 (seed-0 first run, the quirk #1 diagnosis, the separator fix, the batch split), B5 complete 2026-10-24, B4 2026-10-12, B3 2026-10-12, B2 2026-10-12. **Gate 1 passes only on adult** (Q13 option (a)) |
| Superseded document | The web spec doc "Association-Rule Calibration for ReTabSyn: Reproducible Experiment Specification" (claude.ai/code/artifact/143e617a-aec5-4e0b-a970-05e18fc315a7). Where it differs from `docs/ar/*`, `docs/ar` wins. Main differences: data built from `adult.zip` (same rows); the definition of vanilla; the two sampling settings; the environment; the flags; open questions Q2–Q5 |

## 2. Evidence register

None of this is an ACTUAL model result. Labels:
- **REFERENCE:** computed in the Claude web sandbox with the `reference/ar/` code on `adult-all.csv`. That file was checked to be UCI `adult.data` followed by `adult.test` in file order, with the trailing "." on labels stripped:
  - row 0 is the first line of `adult.data`;
  - row 32,561 is the first line of `adult.test`;
  - row 48,841 is the last line of `adult.test`;
  - raw label totals are 37,155 / 11,687, and 3,620 rows contain "?".

  `adult.zip` should therefore reproduce every REFERENCE number. Sandbox library versions: pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, scikit-learn 1.8.0, mlxtend 0.25.0, statsmodels 0.15.0.
- **TOY:** a one-context simulation.
- **STAND-IN:** a small probability-table generator. It is **not** GReaT.
- **CODE:** read from code, as confirmed by the repository audit.

### 2.1 Rule pipeline on Adult (REFERENCE)

**Seed 0 counts.** For seeds 1–2 see `protocol.md` §4.8.

| Quantity | Value |
|---|---|
| Clean / test / pool / train / mining / validation rows | 45,222 / 9,045 / 36,177 / 1,000 / 500 / 500 |
| Items seen in the 1,000 rows | 112 |
| Candidates / validated | 457 / 137 (10 hard + 127 soft) |
| Soft rules after duplicate removal | 108: 26 with a 1-item LHS, 82 with a 2-item LHS; 10 have `income` in the LHS |
| Target rules | 67 (consequent columns: relationship 44, sex 21, workclass 2) |
| Held-out rules | 41 (consequent columns: age, marital-status) |
| Forbidden pairs | 11 |
| Soft target range | 0.476–0.973 (3 below 0.5, 23 below 0.6, 1 above 0.97) |
| Gate 1 count | 103 (passes) |

**Target and held-out columns at seeds 1 and 2:**

| Seed | Target columns | Held-out columns |
|---|---|---|
| 1 | age, education, relationship, sex | hours-per-week, marital-status, workclass |
| 2 | hours-per-week, marital-status, relationship, sex | age, education, occupation |

**Floor, seed 0** (the 1,000 training rows scored against the test split):

| Rules | wMAE | Exaggeration | Exception retention | Hardening | Logit slope |
|---|---|---|---|---|---|
| Target (67) | 0.0295 | +0.0119 | 1.015 | 0 | 0.880 |
| Held-out (41) | 0.0292 | +0.0220 | 0.924 | 0 | 0.956 |

The positive floor exaggeration is selection bias (winner's curse): rules are kept because they look strong in the training rows. This is open question Q2.

**Frozen bins, seed 0:**

| Column | Own item (share) | Interior edges |
|---|---|---|
| age | none | 26, 33, 41, 49.2 |
| capital-gain | 0 (92.2%) | 4064, 7298, 9812 |
| capital-loss | 0 (95.2%) | 1740, 1887, 1977 |
| hours-per-week | 40 (47.0%) | 30, 45, 50 |

**Itemization test fixture.** The raw row (42, Self-emp-inc, 204598, Assoc-voc, 11, Married-civ-spouse, Other-service, Husband, White, Male, 3464, 0, 80, United-States, <=50K) becomes these 13 items:

`age=[41,49.2)`, `workclass=Self-emp-inc`, `education=Assoc-voc`, `marital-status=Married-civ-spouse`, `occupation=Other-service`, `relationship=Husband`, `race=White`, `sex=Male`, `capital-gain=<4064`, `capital-loss=0`, `hours-per-week=>=50`, `native-country=United-States`, `income=<=50K`.

**Hard rules, seed 0.** Six have zero exceptions in the 1,000 rows. Three of those six are soft in the test split (marked ⚠).

| Rule | Target (n_A) | Test confidence |
|---|---|---|
| {relationship=Husband} → {marital-status=Married-civ-spouse} | 1.000 (394) | 1.0000 |
| {relationship=Husband} → {sex=Male} | 1.000 (394) | 0.9997 |
| {marital-status=Married-civ-spouse, sex=Male} → {relationship=Husband} | 0.987 (399) | 0.9905 |
| {education=Some-college, income=>50K} → {marital-status=Married-civ-spouse} | 1.000 (38) | 0.9074 ⚠ |
| {occupation=Machine-op-inspct} → {workclass=Private} | 0.984 (64) | 0.9546 |
| {occupation=Machine-op-inspct, race=White} → {workclass=Private} | 1.000 (50) | 0.9478 ⚠ |
| {relationship=Wife} → {sex=Female} | 1.000 (58) | 1.0000 |
| {relationship=Wife} → {marital-status=Married-civ-spouse} | 0.983 (58) | 0.9955 |
| {marital-status=Married-civ-spouse, occupation=Craft-repair} → {sex=Male} | 0.986 (73) | 0.9849 |
| {marital-status=Married-civ-spouse, occupation=Farming-fishing} → {relationship=Husband} | 1.000 (27) | 0.9444 ⚠ |

**Forbidden pairs, seed 0.** Together they appear in 0.63% of real test rows and in 0% of training rows.

| Pair | E_mine | E_val | Real test rate |
|---|---|---|---|
| relationship=Husband & sex=Female | 63.2 | 69.9 | 0.011% |
| marital-status=Never-married & relationship=Husband | 62.9 | 64.5 | 0.000% |
| marital-status=Divorced & relationship=Husband | 27.9 | 28.7 | 0.000% |
| marital-status=Married-civ-spouse & relationship=Unmarried | 22.6 | 24.8 | 0.000% |
| relationship=Wife & sex=Male | 15.2 | 23.2 | 0.000% |
| age=>=49.2 & relationship=Own-child | 13.4 | 16.2 | 0.387% |
| marital-status=Never-married & relationship=Wife | 7.8 | 10.8 | 0.000% |
| capital-gain=[7298,9812) & income=<=50K | 9.3 | 10.7 | 0.022% |
| capital-gain=>=9812 & income=<=50K | 5.4 | 9.9 | 0.055% |
| marital-status=Widowed & relationship=Husband | 5.2 | 6.2 | 0.000% |
| age=<26 & education=Masters | 5.6 | 6.0 | 0.155% |

**Worked rule: {marital-status=Married-civ-spouse} → {sex=Male}** (a target rule at seed 0):

| Split | n | n_A | n_Ab | Confidence | Base rate of Male | Lift |
|---|---|---|---|---|---|---|
| Mining | 500 | 217 | 191 | 0.880 | 0.660 | 1.334 |
| Validation | 500 | 243 | 208 | 0.856 (Fisher p 1.7e-19) | 0.664 | 1.289 |
| All training (target) | 1,000 | 460 | 399 | 0.8674 (Wilson 0.833–0.895) | 0.662 | 1.310 |
| Test (truth) | 9,045 | 4,149 | 3,683 | 0.8877 | 0.669 | 1.326 |

**Lever diagnostic, seed 0.** Measured on training rows only. A column "fixes" the consequent where P(b | A, Z=z) is ≥ 0.95 or ≤ 0.05, counting only strata with at least 5 rows. For each target rule, take the column that fixes it for the largest share of region rows.

| Share of region rows fixed by one other column | Target rules (of 67) |
|---|---|
| ≥ 50% | 31 |
| ≥ 80% | 30 |
| ≥ 90% | 27 |

- At ≥ 80%, by consequent column: 48% of relationship rules, 43% of sex rules, 0% of workclass rules.
- For Married → Male, `relationship` fixes the consequent for 98% of region rows.
- The count is an upper bound: rules whose whole region is already near 0.95 also count.

**Example calibration pairs** (pair builder run on real rows, seed 0, a single rule with λ supplied by hand):
- **Lowering the confidence.** λ = −2.0137 (t = 0.8674, s = 0.98), q = 0.8822. This gives 61 pairs, all with chosen " sex is Female" and rejected " sex is Male". Prompt of the first pair:
  `workclass is Private, capital-loss is 0, capital-gain is 0, marital-status is Married-civ-spouse, hours-per-week is 40, fnlwgt is 200569, education is HS-grad, relationship is Wife, race is White, education-num is 9, age is 46, native-country is United-States, occupation is Sales, income is <=50K,`
- **Raising the confidence.** λ = +0.4918 (s = 0.80), q = 0.6205. This gives 399 pairs, with chosen " sex is Male" and rejected " sex is Female". Prompt of the first pair:
  `workclass is Self-emp-inc, capital-loss is 0, capital-gain is 3464, marital-status is Married-civ-spouse, hours-per-week is 80, fnlwgt is 204598, education is Assoc-voc, relationship is Husband, race is White, education-num is 11, age is 42, native-country is United-States, occupation is Other-service, income is <=50K,`
- With joint raking λ from the stand-in, the builder produced 1,439 pairs over 8 consequent items. 26% preferred exceptions; q ranged from 0.51 to 1.00.

**Generic-rule checks on Adult** (REFERENCE, computed at the handoff with `reference/ar/generality_checks.py`; they check that the generic rules in protocol §13 leave Adult unchanged and give the profiler's expected output):

| Check | Result |
|---|---|
| S14, highest top-value share among the 13 transaction columns (1,000 training rows) | Seed 0: 0.952; seed 1: 0.963; seed 2: 0.946 (all `capital-loss`). No column reaches 0.99, so S14 removes nothing |
| S15, distinct values in the pool (36,177 rows) | `age` 73, `fnlwgt` 23,065, `education-num` 16, `capital-gain` 119, `capital-loss` 92, `hours-per-week` 96. All > 15, so inference gives Adult's 6 numeric columns (every categorical column is text) |
| Profiler, single-column dependencies (pool) | Exactly 2 flags: `education` → `education-num` and `education-num` → `education`, share 1.0000, 16 values |
| Profiler, multi-column determination (pool halves) | Flags: `education` (accuracy 1.0000) and `education-num` (R² 1.0000). Next highest: `native-country` 0.9106 |
| Profiler, top-value share (pool) | Highest 0.953 (`capital-loss`). No near-constant column |
| Profiler, single-column leakage for `income` (pool) | No flag. Highest AUROC 0.778 (`relationship`), then 0.769 (`marital-status`) |

The profiler thus recovers the `education-num` exclusion on its own. The `fnlwgt` exclusion is a domain decision (a sampling weight) that no profiler check flags.

### 2.2 Toy DPO (TOY)
Source: `reference/ar/toy_dpo_9010.py`.

**Setup:**
- One context and two values. The single parameter is u = logit P(b).
- Loss: ReTabSyn's DPO-Positive with an optional soft label, λ_reg = 0.1.
- Optimisation: full-batch gradient descent, learning rate 0.5, 200,000 steps, stopping if |u| > 60.
- No data rows and no neural network.

| Pair construction | Initial p | β | Final p | Pure-DPO prediction | DPO+DPOP prediction |
|---|---|---|---|---|---|
| 90/10 hard pairs | 0.70 | 0.1 | 1.000000 | 1.000000 | 1.000000 |
| 90/10 hard pairs | 0.70 | 1.0 | 0.949939 | 0.954545 | 0.949939 |
| 90/10 hard pairs | 0.90 | 0.1 | 1.000000 | 1.000000 | 1.000000 |
| 90/10 hard pairs | 0.90 | 1.0 | 0.986472 | 0.987805 | 0.986472 |
| All pairs prefer b | 0.70 | 0.1 | 1.000000 (stopped at step 75,111) | none (no finite optimum) | none (no finite optimum) |
| Residual soft label, q = 0.5337 / 0.7941 | 0.70 | 0.1 / 1.0 | 0.900000 | 0.900000 | 0.900000 |
| Residual soft label, q = 0.5 / 0.5 | 0.90 | 0.1 / 1.0 | 0.900000 | 0.900000 | 0.900000 |
| Residual soft label, q = 0.5597 / 0.9167 (b′ chosen) | 0.99 | 0.1 / 1.0 | 0.900000 | 0.900000 | 0.900000 |

- Hard pairs aimed in the direction of the gap: 0.887 at step 50, 0.961 at 100, 0.995 at 200, 1.000 from step 800 on.
- Temperature arithmetic (exact, binary, one token): sampled at T = 0.7, true values 0.60 / 0.80 / 0.90 / 0.95 become 0.641 / 0.879 / 0.958 / 0.985.

### 2.3 Pipeline test with a stand-in generator (STAND-IN; not GReaT/ReTabSyn)
**Setup:**
- Seed-0 rules.
- The generator is `TinyARGenerator`: a probability table over the itemized columns, each column with at most 2 parents.
- Three pools of 30,000 rows per temperature (sampling seeds 100–102).
- Scored against the 9,045 test rows; values are means over the 3 pools.

| Method | Target wMAE | Held-out wMAE | Target exaggeration | Target exception retention | Forbidden-pair rate |
|---|---|---|---|---|---|
| Floor (real training rows) | 0.030 | 0.029 | +0.012 | 1.02 | 0.0% |
| Stand-in, T = 1.0 | 0.050 | 0.048 | −0.040 | 1.33 | 6.9% |
| Stand-in, T = 0.7 | 0.079 | 0.074 | +0.042 | 0.57 | 2.0% |
| T = 0.7 + hard filter | 0.081 | 0.077 | +0.048 | 0.48 | 0.0% |
| T = 0.7 + rake + reject | 0.034 | 0.049 | +0.013 | 0.99 | 1.9% |
| T = 0.7 + rake + resample | 0.032 | 0.051 | +0.011 | 1.04 | 1.8% |

**Efficiency of the post-hoc baselines:**
- Rake + reject accepted 2,050 / 2,474 / 2,447 rows of 30,000 (6.8% / 8.2% / 8.2%).
- Rake + resample produced 18.2% / 17.5% / 18.0% duplicate rows.
- The effective sample size (ESS) fraction was 0.745 / 0.766 / 0.757.
- The hard filter kept 97.5% of rows.

**Lessons, as pipeline evidence only:**
- Temperature alone flipped the sign of the exaggeration.
- Hard filtering did nothing for soft calibration.
- Raking reached the floor on target rules and improved held-out rules (0.074 → 0.049), but only at about 8% acceptance or with 18% duplicates.

### 2.4 Code facts that shape the protocol (CODE)
Summarised from `markdowns/main_repo_audit.md`. Section numbers refer to that audit.

- **Origin of `main`.** `main` = public `80bfe73` + 8 local commits (§1.4).
  - The DPO stage is byte-identical to the public code.
  - Pretraining uses stock `be_great.GReaT`, because `CustomGReaT` was never published and the public commit cannot run.
  - `--shuffle_data` is a row shuffle with `random_state=42+test_idx`.
- **`DPOConfig` (§4b).** The code sets only β, `output_dir`, epochs, `logging_steps=10` and `save_steps=100`. Everything else falls back to library defaults:
  - learning rate 1e-6 (TRL 0.13.0);
  - batch size 8 and seed 42;
  - no checkpoint limit;
  - evaluation never runs.
- **Train/test split (§4c).** Both scripts split by `SOURCE_LABEL`; `pretrain.py` needs `--split_label` to do so. Without the column, they fall back to different seeds (42 versus 42+test_idx). The DPO pair train/eval split is unseeded.
- **SMOTE (§4d).**
  - `-114514` means 5N rows when N ≤ 1,000; `-r` means r·N; the default is −1.
  - SMOTE rows are concatenated into the training data. DPO pairs are built from real + SMOTE rows.
  - The number of rows to sample is the pre-SMOTE N.
  - Rows are bucketed by all categorical columns, so on Adult most SMOTE rows are copies of real rows (not measured).
- **Sampling (§4e).**
  - Temperature 0.7. top_k is **50** (the transformers default, never overridden); top_p is 1.0. Generation batch k = 100.
  - The start column is the first column, with values drawn from the augmented frame.
  - `max_length` = 1.5 × the token count of row 0, and the two scripts use different rows.
  - Malformed rows are dropped silently, and `sample()` can return fewer rows without raising an error.
- **Seeds (§4f).**
  - The training seed is always 42, and sampling is unseeded.
  - `import smote` prints an example and reseeds NumPy to 42.
- **Model (§4g).** Backbone `gpt2`, full fine-tuning, fp16 in pretraining.
- **Loss (§4j).**
  - The DPO-Positive penalty is added outside the sigmoid and is not multiplied by β.
  - Log-probabilities are sums over completion tokens, including EOS.

### 2.5 Reference files (provenance; do not edit)

| File | sha256 | What it is | Executed? |
|---|---|---|---|
| `reference/ar/assoc_audit.py` | `ee58ba060fdd2f83512c9dda1cac6d76542bbd9c3c44b97289bb30178594bbea` | Itemizer, mining, validation, targets, forbidden pairs, metrics, raking and filters, stand-in generator, demo | Yes (REFERENCE, STAND-IN) |
| `reference/ar/retabsyn_calibration.py` | `f6e7ec6df5a9ec395a8cba051f4190615713fefa8dd71ee55e3c35fa2a2c1800` | Calibration pair builder, soft-label collator, soft-label DPO-Positive trainer, sampler with order logging | Pair builder only. The trainer, collator and sampler were syntax-checked but **never run** |
| `reference/ar/toy_dpo_9010.py` | `1268a3c6a6f885176277eb74fb6c279e3cd4c61329fe3e807d6a47f81ed7bd9d` | Toy fixed-point simulation | Yes (TOY) |
| `reference/ar/extract_facts.py` | `c301d2aed0cc51010cc4e56ea93d6f1a2b85b7828d35b61c59861fe0cab09a00` | Prints split sizes, bins, rule counts, the hard and forbidden lists, Married → Male | Yes |
| `reference/ar/extract_facts2.py` | `9e1278614a2f17f024ac8a125dfee109042d5b1cd15549164456139f16e63d11` | Hard-rule test confidences, example pairs, stand-in structure | Yes |
| `reference/ar/extract_facts3.py` | `0f229d2a3700db97f4ca2cf8da457965a31bbb23661f8a78539bb9703c931f3e` | Lever diagnostic, toy predictions | Yes |
| `reference/ar/generality_checks.py` | `e5075f2f9c5d4323679a38af2e932dfae0e1d8c22872892d3d1e85acbe73bd80` | Generic-rule checks on Adult: S14, S15 and the profiler's expected output (§2.1) | Yes (REFERENCE) |

These scripts expect `data/adult-all.csv` relative to the working directory (see `protocol.md` §3.4). `generality_checks.py` also imports `assoc_audit.py` from the same folder.

### 2.6 mlxtend 0.23.4 reproduces the §4.8 regression (REFERENCE, on the locked environment)

Measured on 2026-10-12 to settle Q12. The **`reference/ar/assoc_audit.py` pipeline** (not the `assoc/` port, which does not exist yet) was run on the real Adult data prepared by `assoc/prepare_data.py`, inside `retabsyn_ar`: mlxtend 0.23.4, scipy 1.15.3, statsmodels 0.15.0, pandas 2.3.3, numpy 2.2.6, Python 3.10.21. The sandbox that produced the original numbers used mlxtend 0.25.0, pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, statsmodels 0.15.0.

| Seed | Candidates | Validated | Hard | Soft | Soft after duplicate removal | Target | Held-out | Forbidden | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 457 | 137 | 10 | 127 | 108 | 67 | 41 | 11 | exact |
| 1 | 449 | 154 | 6 | 148 | 129 | 88 | 41 | 10 | exact |
| 2 | 455 | 157 | 11 | 146 | 120 | 97 | 23 | 10 | exact |

Every cell matches `protocol.md` §4.8. So the whole mining, validation, Holm-correction, duplicate-removal, target/held-out split and forbidden-pair chain is version-insensitive across this library gap, on this data.

**What this does and does not show.** It shows that the locked environment reproduces the REFERENCE rule counts, which is what Q12 asked. It does **not** discharge roadmap B2: the §4.8 regression must still pass for the dataset-agnostic `assoc/` port, which is the actual acceptance test for the port, and the seed-0 checks in §2.1 (bin edges, the 112-item vocabulary, the training-side Married -> Male counts) have not been re-measured here.

### 2.7 Rule pipeline in `assoc/` (ACTUAL rule mining, CPU; 2026-10-12, Prompt 3)

The dataset-agnostic port of `reference/ar/assoc_audit.py` is `assoc/{itemize,rules,metrics,baselines}.py`
with the entry point `python -m assoc.mine_rules --dataset <d>`; the settings come from
`configs/ar/rules.yaml` (= protocol S11–S29, S51). These are real runs of our own code on the
prepared data, not REFERENCE numbers; the four committed files per seed are
`results/ar/<d>/rules/s{s}/{bins,rules,forbidden,summary}.json`.

**Regression (protocol §4.8) — exact for every Adult seed:**

| Seed | Candidates | Validated | Hard | Soft | Soft after duplicate removal | Target | Held-out | Forbidden | Gate 1 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 457 | 137 | 10 | 127 | 108 | 67 | 41 | 11 | 103 PASS |
| 1 | 449 | 154 | 6 | 148 | 129 | 88 | 41 | 10 | 105 PASS |
| 2 | 455 | 157 | 11 | 146 | 120 | 97 | 23 | 10 | 102 PASS |

Also reproduced exactly at seed 0 (§2.1): the frozen bins (`age` 26/33/41/49.2; `capital-gain` 0 +
4064/7298/9812; `capital-loss` 0 + 1740/1887/1977; `hours-per-week` 40 + 30/45/50), the 112-item
vocabulary, the 13-label itemization fixture, the training-side Married → Male counts
(mining 217/191 = 0.880, validation 243/208 = 0.856, all 1,000 rows 460/399 = 0.8674 with Wilson
0.833–0.895), the soft-target spread (0.476–0.973; 3 below 0.5, 23 below 0.6, 1 above 0.97, all on
the 127 validated soft rules), the ten hard rules with their targets and region sizes, and the
eleven forbidden pairs with their E_mine/E_val. The target and held-out consequent columns match
§2.1 for all three seeds. The floor and the test-side counts are **NOT RUN**: only `assoc/score.py`
may read the test split (roadmap B3).

**Equivalence with the reference module** (`tests/test_reference_equivalence.py`, which imports
`reference/ar/assoc_audit.py`): on the Adult seed-0 rows, the itemizer spec, item frame, one-hot
vocabulary, candidates, validated rules, finalized targets, duplicate removal, target/held-out
split, forbidden pairs, `confidences`, `calibration_metrics`, `forbidden_violation_rate`, the hard
filter, raking, rejection, resampling and the residual soft labels all agree.

**Every dataset, same code** (ACTUAL for the CONFIRMED cards, SMOKE for wilt):

| Dataset | Seed | Transaction columns (S14 dropped) | Items | Candidates | Validated | Soft | Target / held-out | Forbidden | Gate 1 (≥ 20) |
|---|---|---|---|---|---|---|---|---|---|
| adult | 0/1/2 | 13 (0) | 112/102/104 | 457/449/455 | 137/154/157 | 127/148/146 | 67/41, 88/41, 97/23 | 11/10/10 | 103/105/102 **PASS** |
| diabetes_UCI | 0 | 19 (13) | 79 | 326 | 13 | 13 | 7 / 6 | 0 | 9 **FAIL** |
| diabetes_UCI | 1 | 19 (13) | 77 | 362 | 25 | 25 | 20 / 4 | 0 | 13 **FAIL** |
| diabetes_UCI | 2 | 20 (12) | 81 | 366 | 33 | 33 | 10 / 16 | 0 | 14 **FAIL** |
| BRFSS | 0 | 13 (0) | 54 | 249 | 22 | 22 | 7 / 13 | 2 | 12 **FAIL** |
| BRFSS | 1 | 13 (0) | 54 | 224 | 35 | 35 | 24 / 8 | 2 | 24 **PASS** |
| BRFSS | 2 | 13 (0) | 54 | 245 | 31 | 31 | 19 / 8 | 0 | 28 **PASS** |
| wilt (SMOKE) | 0 | 6 (0) | 27 | 129 | 97 | 95 | 68 / 19 | 6 | 71 (smoke only) |

**Gate 1 verdicts (S29, §13 G9).** The threshold was fixed before these results and is unchanged.
- **adult: PASS** at all three seeds (103/105/102).
- **diabetes_UCI: FAIL** at all three seeds (9/13/14). No hard rules and no forbidden pairs at any
  seed; the soft targets never exceed 0.781. The 21 medication columns carry almost no pairwise
  structure at N = 1,000: 12–13 of them are near-constant and S14 drops them per seed, and the
  rules that survive Holm are all among the six count columns (for example
  `{num_lab_procedures>=60, num_medications>=21} -> {number_diagnoses=9}`, target 0.740).
- **BRFSS: FAIL at seed 0** (12), PASS at seeds 1 (24) and 2 (28). Seed 0's 22 validated soft rules
  include a cluster of heart-disease rules with targets 0.47–0.59, below the Gate 1 window.
  §13 G9 requires every seed to pass, so BRFSS is stopped as well.
- Consequence: **only adult is runnable** into Phase 1. Both study datasets are marked not runnable
  in §5; nothing was tuned or re-thresholded in response. The user accepted this on 2026-10-12
  (Q13, option (a)): the two failures are reported as findings, `n_train` stays at 1,000, and Phase 1
  runs on adult alone unless a further dataset is added through Prompt 7.

**Profiler** (`python -m assoc.profile --dataset <d>`, protocol §13 G5). On Adult it reproduces the
REFERENCE output in §2.1 exactly: exactly two dependency flags (`education` ↔ `education-num`,
share 1.0000, 16 values), determination flags for those two only (accuracy 1.0000 and R² 1.0000;
next highest `native-country` 0.9106), no near-constant column (highest 0.9533, `capital-loss`), no
leakage flag (highest AUROC 0.778 `relationship`, then 0.769 `marital-status`), S15's inference
gives exactly the six numeric columns from the pool distinct counts (73/23,065/16/119/92/96), SMOTE
invents no value, and S42 `max_length` = 142 ≤ 1,024. Committed per dataset as
`results/ar/<d>/profile.{md,json}`, each recording its card's status and sha256.

**Context limit (S46):** `max_length` 142 (adult), 333 (diabetes_UCI), 273 (BRFSS), 103 (wilt, SMOKE)
— all inside GPT-2's 1,024.

**SMOTE check (S17, §13 G2).** On Adult and diabetes_UCI (text categoricals) SMOTE invents nothing.
On BRFSS the card's `text_codes` are what make that true: without them, the share of SMOTE rows
carrying a value no training row has is 0.907 (`_AGEG5YR`), 0.701 (`GENHLTH`), 0.714 (`_AGE_G`),
0.530 (`_SMOKER3`), 0.469 (`SMOKE100`) down to 0.036 (`_RFBMI5`); with them it is 0.000 everywhere
(`results/ar/BRFSS/profile.md`).

### 2.8 Model integration, sampler, scorer and Gate 2 (2026-10-12, Prompt 4, roadmap B3)

The flags, the sampler, the scorer and the Gate 2 evaluator are built and checked. **No model has
been trained on real data yet:** the only GPU work remains the tiny environment check, so every
number in this section is either ACTUAL on real rows with no model (the floors) or SMOKE.

**The protocol §5.2 flags (vanilla files).** `git diff main -- pretrain.py DPOFeatureAndTarget.py`
adds nothing but the flags and their guards: `pretrain.py` gains `--seed` and
`--skip_final_sample` (+23/−8 lines), `DPOFeatureAndTarget.py` gains `--seed`,
`--learning_rate`, `--batch_size`, `--save_strategy`, `--pair_split_seed` and
`--skip_final_sample` (+60/−13). Each value flag defaults to `None` and is read only inside an
`if args.<flag> is not None:` guard that fills an extra-kwargs dictionary, so with the flags absent
the code passes exactly the same arguments as before; `--skip_final_sample` wraps the existing
`sample()` and its `to_csv` in an `else` branch. `tests/test_vanilla_flags.py` proves this
statically: it diffs the two files' option tables against `main` (the difference must be exactly
the §5.2 list), checks every added default, checks that each flag is read only inside its guard,
and checks that no other protected vanilla file differs from `main`. GPU check A below is the
behavioural half.

**New code.** `assoc/vanilla.py` (the §5.3 command lines, the derived A folder names, the §5.4 log
checks, the §2.2 run layout), `assoc/train.py` (the A/B wrapper: manifest, `DONE`, §5.4 checks,
the augmented-frame hash), `assoc/sample.py` (protocol §6), `assoc/utility.py` (§7.3 for all three
target types), `assoc/privacy.py` (§7.4), `assoc/score.py` (§7.1–§7.6), `assoc/gate2.py` (§9),
`assoc/b3_checks.py` and `slurm/ar/b3_gpu_checks.sbatch` (the two GPU checks). `assoc/augment.py`
gained the order-invariant frame hash and the vanilla CSV reader; `assoc/runs.py` now writes strict
JSON (a non-finite metric becomes `null`, not `NaN`). The G1 literal scan still passes over
`assoc/` and `slurm/ar/` with an empty allow-list (one wording collision was reworded, as before:
"NO" in a comment of the new job script).

**Augmented-frame hash (protocol §6 step 1).** `augment.frame_fingerprint` sorts the rows
canonically before hashing, with the column names and their order in the hash, so the row shuffle
`pretrain.py` applies cannot change it, while a changed value, a changed column order or a
duplicated row all do. `augmented_frame_fingerprint` is what A's, B's and every sampler's manifest
records. It is tested against a **direct** call of `smote.generate_smote_synthetic` with the
vanilla arguments: the helper's SMOTE rows are frame-equal to that call's, and the hash of
`train + direct call` equals the helper's hash (`tests/test_augment_hash.py`, 10 tests).

**Floors and real-data references (ACTUAL, real rows, no model).** `python -m assoc.score
--dataset <d> --seed 0 1 2 --floor` scores each seed's 1,000 real training rows against that
dataset's test split, which is both the §7.1 floor and the §7.3 real-data reference. Committed to
`results/ar/<d>/phase1/floor_and_real/{s0,s1,s2}.json, summary.csv, summary.md` for all three
CONFIRMED datasets. Target-rule floor per seed:

| Dataset | Seed | wMAE | Exaggeration | Retention | Primary utility | Real test forbidden rate |
|---|---|---|---|---|---|---|
| adult | 0 | 0.0295 | +0.0119 | 1.0152 | 0.8133 (AUROC) | 0.630% |
| adult | 1 | 0.0348 | +0.0160 | 0.9296 | 0.8174 | 0.287% |
| adult | 2 | 0.0393 | +0.0109 | 0.8968 | 0.8228 | 0.044% |
| diabetes_UCI | 0 | 0.0469 | +0.0405 | 1.1241 | 0.5682 (macro OvR AUROC) | n/a (no forbidden pairs) |
| diabetes_UCI | 1 | 0.0583 | +0.0307 | 1.5192 | 0.5598 | n/a |
| diabetes_UCI | 2 | 0.0463 | +0.0420 | — (no rule in the retention window) | 0.5623 | n/a |
| BRFSS | 0 | 0.0408 | +0.0357 | 0.7132 | 0.7209 (AUROC) | 0.222% |
| BRFSS | 1 | 0.0246 | −0.0010 | 0.9516 | 0.7226 | 0.496% |
| BRFSS | 2 | 0.0343 | +0.0325 | 0.8842 | 0.7084 | n/a (no forbidden pairs at this seed) |

The floor's exact-copy share is 1.000 and its median DCR is 0.000 at every seed, as it must be: the
table *is* the training rows. These are floors for two datasets that Gate 1 already stopped
(§2.7); they are recorded because the scorer must be proven on every CONFIRMED card, not because
diabetes_UCI or BRFSS became runnable.

**Adult seed-0 regression, exact (§2.1).** Reproduced by `assoc/score.py` on the cluster, in
`retabsyn_ar`: target rules wMAE 0.029549, exaggeration +0.011885, retention 1.01524, hardening 0,
logit slope 0.88016; held-out rules wMAE 0.029242, exaggeration +0.021994, retention 0.92379,
hardening 0, logit slope 0.95573; real test forbidden-pair rate 0.63018%; and the test-side counts
of `{marital-status=Married-civ-spouse} -> {sex=Male}`: n_A 4,149, n_Ab 3,683, test confidence
0.88768, against the training-side target 0.86739 (460 / 399). Every §2.1 floor number now
matches. Locked in by `tests/test_adult_floor.py`, which also checks that no `assoc/` module
outside the scorer names the test file.

**Sampler (protocol §6).** `python -m assoc.sample --dataset <d> --seed <s> --stage A|B --setting
model|default --n 10000`. It rebuilds the augmented frame and hashes it, rebuilds GReaT the way
`DPOFeatureAndTarget.py` does (`GReaT(llm="gpt2")`, `.model` from the checkpoint,
`_update_column_information`, `_update_conditional_information`), computes S42's `max_length` and
stops if it exceeds 1,024 (S46), applies S40's setting to the generation config and logs the
effective config, then runs its own seeded loop (S45; a fixed seed per seed/stage/setting) that
mirrors be_great 0.0.9 `_legacy_sample` — the same start sampler built once outside the loop, the
same `generate(input_ids=…, max_length=L, do_sample=True, temperature=T, pad_token_id=50256)`
call, the same `_convert_tokens_to_text` decoding — and counts every sequence. `be_great` is not
modified. The parser is the strict one: split on ",", then on " is ", first occurrence of each
known column wins; a row is valid only when every card column is present, no value is the literal
`"None"`, and every numeric column parses. Failures are counted by reason
(`none_value`, `missing_columns`, `numeric_unparsable`) with up to three example texts per reason,
so a failure can be read rather than guessed. Outputs: `samples.csv` (card order, numeric columns
typed), `order.csv` (the column written at each position), `sample_stats.json`, the manifest, then
`DONE`. `tests/test_sample_parser.py` (19 tests) checks the parser and the order logging on
hand-written generated texts for the Adult card and for the BRFSS card (whose text-coded
categoricals must stay text), plus the S40 settings and the S45 seed table.

**Scorer (protocol §7.1–§7.6).** `assoc/score.py` is the only module that reads the test split. Per
table it writes the §7.1 metrics for the target, held-out and hard rule sets, a per-rule table (the
test-split truth next to the table's own counts), the §7.2 forbidden rate next to the real test
rate, §7.3 utility, §7.4 DCR and exact copies with the holdout and SMOTE references, and the §7.6
diagnostics (the parse-failure rate, and per rule the share of region rows whose consequent column
was generated after all its LHS columns, with the weighted error split by that order). Utility
covers all three target types: binary and multiclass share the six classifiers (AUROC / macro
one-vs-rest AUROC, with ECE and Brier for logistic regression and XGBoost), regression uses the
five regressors (R², RMSE); the primary utility (S58) is the mean over models.
`tests/test_utility.py` (19 tests) computes ECE, Brier, macro AUROC and RMSE by hand and checks the
end-to-end path on tiny hand-made binary, multiclass and regression tables, including the class
alignment (a class missing from the training table gets probability 0 in every row) and the
missing-class and single-class flags. `tests/test_score_units.py` (17 tests) does the same for the
per-rule table, the order diagnostics and the privacy metrics, each with hand-computed values.

**Gate 2 evaluator (protocol §9).** `python -m assoc.gate2 --dataset <d>`. The decision is a pure
function of a metrics structure, so it can be tested directly; the evaluator recomputes every input
from the saved samples in its own process (it re-scores each table rather than reading a score
file) and verifies each table's folder itself (`DONE`, `manifest.json`, `samples.csv`,
`sample_stats.json`, the row count, the recorded parse-failure rate). It applies §9.1's
preconditions and §9.2's table with the settled readings — exaggeration relative to the floor (Q2)
and condition (c) in every seed (Q3) — and writes `docs/ar/<d>/gate2.md` (inputs with artifact
paths, every condition per seed, the verdict, the default-setting comparison, B versus A) and
`results/ar/<d>/gate2.json`. `tests/test_gate2.py` (26 tests) drives every outcome from hand-made
tables: GO via (a), via (b) and via (c); the strongest case; "STOP: no problem"; "STOP: sampler
only"; "Mixed"; and five ways to fail a precondition. Two tests pin the settled answers: a table
that merely copies the training rows cannot trigger condition (b), and (c) fails when one seed sits
inside the window. Plumbing checked end to end on adult seed 0 with no samples on disk: the
evaluator recomputes the floor in process (0.0295 / +0.0119 / 1.0152, matching §2.1) and reports
`STOP: precondition failed`, naming each missing table. That run was written to the scratchpad, not
to `docs/ar/adult/`, so no misleading verdict is committed.

**GPU check A — the vanilla path (SMOKE, job 41146 on `dgx-v100-01`, 2026-10-12).** The tiny
environment check re-run with the **modified** scripts and **no** new flag: both scripts exited 0,
A's two folders carry their derived names (`greatgpt2_checkpoint_slice50_0`,
`trained_base_gpt2_slice50_0`), `B/model` exists, the DPO log has one `train_loss` (0.6975) and no
error or traceback, and `DONE` plus `manifest.json` are present. Both scripts still ran their final
`sample()` and wrote their CSV, which is the point: the default path is unchanged. Each of those
two CSVs holds 0 data rows — vanilla be_great's own sampler parses nothing out of a 1-epoch model
trained on 50 rows (known behaviour, §4.4) — so this check proves the plumbing, never a result.

**GPU check B — the sampler (SMOKE, same job).** On check A's model, 200 rows requested in each
setting, capped at 20 batches. All three required confirmations hold:

| Setting | Logged generation config | max_length | Sequences | Valid rows | Parse-failure rate | Frame hash |
|---|---|---|---|---|---|---|
| model | `top_k` 0, temperature 1.0, `top_p` 1.0, `do_sample` true, `pad_token_id` 50256 | 132 (S42; ≤ 1,024) | 2,000 | 0 | 1.0000 | matches check A's |
| default | `top_k` 50, temperature 0.7, `top_p` 1.0, `do_sample` true, `pad_token_id` 50256 | 132 | 2,000 | 0 | 1.0000 | matches check A's |

The hash both settings rebuilt is `1ddab7f780aee47f…`, equal to the one check A recorded for the
same 50-row frame at `--N_aug 0`. The parse-failure rate is 100%, every failure
`missing_columns`, and the recorded example texts say why: the model continues the correct start
prompt with English prose ("age is 37, raising the most thoughts for Tess. …"). A 1-epoch model on
50 rows has not learned the row format, and vanilla be_great's own sampler parsed nothing from the
same checkpoint either, so this is the model, not the sampler. The parse-failure precondition (S55)
is therefore untested against a trained model and will first be exercised by the B5 smoke.
Artifacts: `runs/env_check/b3_checks.json`, `runs/env_check/samples/{model,default}/`,
`slurm/ar_b3_checks-41146.out`.

**Tests:** pytest 304 passing, including the G1 scan and the Adult floor regression.

### 2.9 Phase-2 code: lever check, D1-D3, C and the go/no-go (2026-10-12, Prompt 5, roadmap B4)

All of Phase 2 is built and tested. **No Phase-2 result exists:** Phase 2 runs only after a
dataset's Gate 2 is GO, and no model has been trained on real data yet. Every number in this
section is SMOKE (the GPU check), STAND-IN (the CPU chain below) or ACTUAL on real training rows
with no model (the lever check's step 1 and the floor).

**New code.** `assoc/lever_check.py` (§10.1), `assoc/posthoc.py` (D1-D3, §10.3-§10.5 with the §7.5
efficiency metrics), `assoc/calibrate.py` (the port of `reference/ar/retabsyn_calibration.py`:
pair builder, soft collator, soft-label DPO-Positive trainer, the S76 noise gate and the C
training entry point), `assoc/tune.py` (the §10.7 grid runner and selection rule),
`assoc/gonogo.py` (§11), `assoc/b4_checks.py` + `slurm/ar/b4_gpu_checks.sbatch` (the GPU half of
C's four checks). `configs/ar/phase2.yaml` carries the Phase-2 settings (S70-S77, §10.1-§10.7);
`assoc/metrics.py` gained `training_target_metrics` (the training-side wMAE the tuning selects on);
`assoc/vanilla.py` gained the §2.2 Phase-2 run layout. The G1 literal scan still passes over
`assoc/` and `slurm/ar/` with an empty allow-list.

**C's four required checks (§10.6 step 2) all pass.**

| Check | How | Result |
|---|---|---|
| q = 1 equals `DPOUtils.DPOPositiveTrainer`'s loss | `tests/test_calibrate.py`, a 4-pair batch of log-probabilities through both `dpo_loss` implementations, at beta 1.0 and 0.1 | **exactly equal** (`torch.equal`), losses and both reward tensors. With q = 0.6 the loss differs, so q is really used |
| `pref_prob` survives TRL 0.13 preprocessing and reaches the loss | a real `CalibratedDPOPositiveTrainer` on a tiny GPT-2, on the CPU | present in `train_dataset.column_names` after TRL's map, in `_signature_columns`, in the collated batch (0.62), and the loss equals the soft formula recomputed from the model's own log-probabilities (and differs from the q = 1 value) |
| a decoded pair shows ", " at the junction and ends with EOS | `DPOTrainer.tokenize_row` with the real GPT-2 tokenizer | the last prompt token is `,`, the first completion token starts with `Ġ`, the junction decodes to `", "`, the last token is EOS, and `decode(prompt + completion)` is the original text plus EOS |
| a ~20-pair overfit moves P(b \| context) in lambda's direction | **GPU check**, job 41262 on `dgx-v100-01` (SMOKE), plus a CPU version on a tiny model in the test suite | mean `log pi(chosen) - log pi(rejected)` **4.1699 -> 5.1578 (+0.9879)** with lambda = +1.0, **20/20 pairs rose**, loss 0.6931 -> 0.5930, no non-finite loss. Artifacts: `runs/env_check/b4_checks.json`, `slurm/ar_b4_checks-41262.out` |

The GPU check overfits 20 pairs of `{sex=Male} -> {relationship=Husband}` built from the env-check
slice; its 480 MB checkpoint was deleted afterwards (S82), and `b4_checks.json` keeps every number.
The measured shift (+0.988 against lambda = 1.0) is what the residual-soft-label construction
predicts, but it is a deliberate overfit of a tiny model on 20 pairs: it proves the trainer moves
the conditional in the right direction, never a result.

**Lever check on Adult seed 0 (step 1 ACTUAL on the real training rows; step 2 on a STAND-IN pool).**
Step 1 needs only the 1,000 training rows, and it **reproduces the REFERENCE lever diagnostic of
§2.1 exactly**: a single other column fixes the consequent for at least 80% of the region rows in
**30 of the 67** target rules, and for `{marital-status=Married-civ-spouse} -> {sex=Male}` that
column is `relationship`. Step 2's decomposition was exercised on a STAND-IN pool (30,000 rows
resampled from the real training rows with `relationship` and `sex` perturbed, written to the
scratchpad only, **not** a model sample): 24 rules "within", 6 "mix", 37 "no Z", the mix carrying
6.9% of the weighted gap, so no escalation. The identity `within + mix = c_hat - t` held to
1.7e-16 on every rule, which is the check the decomposition has to pass.

**D1-D3 and C's pairs on the same STAND-IN pool (STAND-IN; plumbing only).** Raking reached all 67
targets (0 stuck, largest deviation 9.4e-05 < 1e-4); D1 kept 88.6% of the pool; D2 accepted 37.1%;
D3 produced 17.0% duplicates, ESS fraction 0.845 for both. C's noise gate (S76) kept 42 of 67
target rules and the builder produced 941 pairs over 6 consequent items, 10.6% of them choosing a
real exception, with lambda in [-1.77, 3.0] (the cap biting) and q in [0.52, 0.95]. The 400-pairs-
per-item cap (S71) bound for `relationship=Husband`. None of these numbers is a result: the pool is
not a model sample.

**Equivalence with the reference pair builder.** `tests/test_calibrate.py` imports
`reference/ar/retabsyn_calibration.py` (and `reference/ar/assoc_audit.py` for its itemizer and rule
types) and compares pair by pair -- prompt, chosen, rejected, `pref_prob`, lambda and the rule item
-- for four lambda vectors covering one rule, a negative lambda and two overlapping rules. The port
agrees exactly.

**Go/no-go evaluator (§11).** `python -m assoc.gonogo --dataset <d>`. Like Gate 2, the decision is a
pure function of a metrics structure, and the inputs are recomputed from the saved samples in its
own process (it re-scores B, C, D1, D2 and D3 and verifies each folder itself). `tests/test_gonogo.py`
(29 tests) drives every outcome from hand-made tables: "Promising" through the cost half of
condition (5) and through the held-out half, "DPO adds little" via D2 and via D3, "Abandon" by each
of its three routes, "Report and ask", and six ways to fail a precondition; two tests pin the Q4
readings, and one pins that §11's table is applied top to bottom. Plumbing checked end to end on
adult seed 0 with no Phase-2 tables on disk: the evaluator recomputed the floor in process
(target wMAE 0.029549, exaggeration +0.011885, retention 1.01524; held-out 0.029242 / +0.021994 /
0.92379 -- every §2.1 value exact) and reported `STOP: precondition failed`, naming each missing
table. That run was written to the scratchpad, not to `docs/ar/adult/`, so no misleading verdict is
committed.

**Tuning grid (S74), approved by the user on 2026-10-12.** Six points in
`configs/ar/phase2.yaml`: learning rate {1e-6, 1e-5, 1e-4} x epochs {1, 3}, batch size 16, on seed
0 only. Selection is the lowest target-rule wMAE against the 1,000-row targets on a fresh
10,000-row model-setting sample, among the points whose primary utility (S58), trained on the
synthetic table and tested on the 1,000 real training rows, is no more than 0.01 below B's.
`tests/test_tune.py` pins the grid on disk against the approved values, the six points, the
selection rule with its guard (including a drop exactly at the guard, which passes) and the
training-side wMAE computed by hand.

**Tests:** pytest 418 passing (304 before), including the four C checks, the raking invariant, the
lever-check identity and the G1 scan.


### 2.10 Batch pipelines and the first end-to-end SLURM smoke (2026-10-12, Prompt 6, roadmap B5)

The two batch pipelines, the twelve job scripts, the runbook and the chain checker are built, and
the Adult Phase-1 chain was submitted through SLURM. **The chain stops at model B**, on a vanilla
crash that is not a smoke artifact: see "The B blocker" below and open question Q14. Every number
in this section is SMOKE.

**New code.** `assoc/plan.py` (the preflight, the `--time` limits, the §8.2/§10.9 matrix, the run
paths and the recorded augmented-frame hash, all in one place so no shell script holds a protocol
number), `assoc/b5_checks.py` (verifies a finished chain), `slurm/ar/pipeline.sh` (shared
submission machinery), `slurm/ar/run_phase1.sh` and `run_phase2.sh`, twelve job scripts
(`prepare, train_A, train_B, sample, score, gate2, pool, lever, d123, tune, train_C, gonogo`; no E,
S77), and `configs/ar/phase2_smoke.yaml` (the same method at smoke sizes; `tests/test_pipelines.py`
checks key by key that only four size keys differ from `configs/ar/phase2.yaml`).
`slurm/ar/common.sh` gained `ar_workdir`, `ar_walltime`, `ar_run` and `ar_gpu_report`.
`assoc/utility.py` gained one guard (below). pytest 496 (418 before), G1 scan included.

**What the pipelines refuse.** `run_phase1.sh` submits nothing when the card is not CONFIRMED
(§13 G10), when Gate 1 failed for any seed (S29, §13 G9) or when S42's `max_length` does not fit
GPT-2's context (S46, §13 G7); `run_phase2.sh` also requires `results/ar/<d>/gate2.json` to say GO.
Verified on disk: `wilt` (DRAFT) and `diabetes_UCI` (Gate 1 9/13/14) are refused, `adult` passes,
and Phase 2 for `adult` is refused with "Recorded verdict: none". `--smoke` turns the card and
Gate 1 refusals into warnings (a smoke proves the pipeline, never a result); S46 stays a refusal.

**Dry runs.** `--dry-run` prints the whole protocol §8.2 matrix with the §5.3 command lines and
their §5.2 flags, then every `sbatch` line it would submit: 19 jobs for three seeds (1 + 2 arrays +
12 samples + 3 scores + 1 gate), 9 for one seed, and 9 for Phase 2 at one seed. Nothing is
submitted.

**Time limits.** `assoc/plan.py`'s `JOB_MINUTES` holds one base figure per job type at a reference
row length of 150 tokens, scaled by the dataset's S42 `max_length` for the GPU jobs (adult 142 ->
x1.0; BRFSS 273 -> x1.82; diabetes_UCI 333 -> x2.22) and rounded up to five minutes. They are
**estimates with a margin, not measurements**; every job now prints `[time] <job>: wall time N s
... exit C` and every manifest records `duration_s`, so the first real run tightens them. Measured
so far (SMOKE, adult seed 0): data and rules 100 s; A at 1 epoch 152 s; one 200-row sampling task
124 s and 154 s.

**The Phase-1 smoke chains (SMOKE, `dgx-v100-01`).** Submitted for all three CONFIRMED datasets at
seed 0, then re-run for Adult after Q14 and Q15 were decided. The Adult chain now **completes end
to end with the real B**: `python -m assoc.b5_checks --dataset adult --phase 1 --seeds 0 --smoke`
reports **22 of 23 checks passing**, the one failure being the `git status` line (this session's
own files were uncommitted when it ran).

| Step | adult (final, jobs 41442-41450) | diabetes_UCI (41319-41327) | BRFSS (41328-41336) |
|---|---|---|---|
| `prepare` (data + rules + preflight) | **exit 0**, 17 s on the DONE skip (100 s cold). Seed-0 rule counts exact against §4.8 | **exit 0**, 134 s | **exit 0**, 119 s (337,967 clean rows) |
| `train_A` | **exit 0**, 587 s at 15 epochs | **exit 0**, 236 s at 1 epoch | **exit 0**, 199 s at 1 epoch |
| `sample A/model`, 200 rows | **exit 0**, 87 s | **exit 0**, 254 s | **exit 0**, 205 s |
| `sample A/default` | **exit 0**, 78 s | **exit 0**, 285 s | **exit 0**, 200 s |
| `train_B`, 1 epoch | **exit 0**, 265 s (230.5 s inside the script) | exit 1: Q14's categorical case | exit 1: Q15, out of GPU memory |
| `sample B/model`, `B/default` | **exit 0**, 85 s and 84 s | not reached | not reached |
| `score` (floor + 4 tables) | **exit 0**, 2,032 s | not reached | not reached |
| `gate2` | **exit 0**, 2,138 s, verdict `STOP: precondition failed` | not reached | not reached |

**What B's own manifest records** (`runs/adult/smoke/phase1/s0/B/manifest.json`, `checks`):
`rewards/margins` rises 0.773 -> 2.583, no NaN loss, and the §5.2 guard's counters, which match the
CPU measurement exactly: 816 firings over 6,000 rows (`capital-gain` 420, `capital-loss` 396, 0
categorical), 755 rows with at least one firing, and 397 pairs with `chosen == rejected`, of which
330 follow a firing and **67 are vanilla quirk #2**.

**The four Adult tables** (SMOKE; 200 rows each, so no metric here means anything):

| Table | `max_length` | Logged `top_k` / temperature | Sequences | Valid rows | Parse-failure rate |
|---|---|---|---|---|---|
| A/model | 142 | 0 / 1.0 | 300 | 200 | 0.1597 |
| A/default | 142 | 50 / 0.7 | 300 | 200 | 0.0291 |
| B/model | 142 | 0 / 1.0 | 500 | 200 | 0.5763 |
| B/default | 142 | 50 / 0.7 | 300 | 200 | 0.2883 |

The two earlier Adult chains are kept in the same log folder as the record of what happened: a
1-epoch A parses almost nothing (0.998 failure rate over 2,000 sequences), which is why the smoke
now trains A for 15 of S32's 50 epochs; B at 1 epoch stays. `assoc.b5_checks` judges a chain by
each job's latest attempt and lists the superseded ones.

**Gate 2 on the smoke tables:** `STOP: precondition failed`, naming each table's row count (200,
not 10,000) and, for three of the four, its parse-failure rate against S55's 5%. With real rows in
the tables this is now a *meaningful* exercise of §9.1 rather than a vacuous one. Written to
`runs/adult/smoke/docs/gate2.md` and `runs/adult/smoke/results/gate2.json`, never to
`docs/ar/adult/`; the job still exits 0 through the documented `ar_run` tolerance.

**The Phase-2 smoke (Adult, SMOKE, jobs 41478-41486 and 41690-41708).** `run_phase2.sh --smoke`
submitted the whole §10.9 chain. What it proved, and what it did not:

| Step | Result |
|---|---|
| `pool` (§10.2) | **exit 0**, 12 s. 300 rows from B in the model setting, parse-failure rate 0.5690, its own S45 sampling seed (stage `pool`), so the pool is not B's evaluation draw |
| `lever` (§10.1) | **exit 3 = ESCALATE**, by design: 2 within, 20 mix, 45 no Z, with the mix carrying 0.519 of the weighted gap, just over the 0.5 threshold. **The chain stopped itself**, leaving everything downstream `DependencyNeverSatisfied`. That is the §10.1 step 3 behaviour working; the escalation itself is a smoke artifact of a 300-row pool from a 15-epoch model, not a finding |
| `d123` (§10.3-§10.5) | **exit 0**, 19 s, submitted by hand past the escalated gate to prove the plumbing. D1 kept 97% of the pool; D2 accepted 3.3% (10 rows); D3 produced 58% duplicates; ESS fraction 0.171; **31 of 67 target rules stuck**, because a 300-row pool has no rows on one side of most regions. All expected at this size |
| `tune` (§10.7, S74) | **exit 0**, 1,597 s, submitted by hand past the escalated gate. All six approved grid points were trained and measured on a fresh 200-row model-setting sample; the utility guard rejected two (`lr1e-06_ep3`, drop 0.0109, and `lr0.0001_ep3`, drop 0.2305) and one point (`lr0.0001_ep1`) parsed 0 rows, leaving 3 eligible; `lr1e-06_ep1_bs16` selected at training-side wMAE 0.2259 against B's 0.2382. In `--smoke` the selection is written only to `runs/adult/smoke/phase2/s0/tuning/`, never to `results/`, so no smoke choice can ever reach a real C |
| `train_C` (§10.6) | **exit 0**, 48 s. 108 pairs over B's pool, trained from B with frozen B as the reference, `train_loss` 0.6780, 0 non-finite losses, `CalibratedDPOPositiveTrainer`. In a smoke the grid point comes from explicit flags (1e-5 / 1 / 16), so the chain's own `tuning_selection.json` handoff is the one link a smoke does not exercise; it is covered by the refusal in `assoc/calibrate.py` and the selection-rule tests (`tests/test_tune.py`) |
| C's two samples (§10.6 step 4) | **exit 0**, 94 s and 82 s. 200 rows each, both generation configs matching S40 |
| `score` (§7) | **exit 0**, 980 s. D1, D2, D3 and C's two tables |
| `gonogo` (§11) | **exit 0**, 1,589 s. Verdict `STOP: precondition failed`, naming each table's 200 rows and its parse-failure rate (B 0.5763, C 0.5859, D2/D3 0.5690) and the lever-check escalation. Written to `runs/adult/smoke/docs/phase2.md` and `runs/adult/smoke/results/gonogo.json` |

So the whole §10.9 chain has now run. `python -m assoc.b5_checks --dataset adult --phase 2 --seeds 0
--smoke` gives **17 of 20** checks: the two that fail are the same fact twice -- the lever check
escalated (`escalate: true`) and the `lever` job therefore exited 3 -- which is the designed stop,
not a pipeline defect. Jobs 41703-41708 ran on 2026-10-14 once `dgx-v100-01` had CPUs again.

**Both smoke chains pass (2026-10-24).** `python -m assoc.b5_checks --dataset adult --smoke` gives
**23 of 23** for Phase 1 and **20 of 20** for Phase 2. The checker now has a third state: in a smoke
run a `lever` job that exits 3 is reported as `ESCALATED (expected, smoke pool)` with its mix share
printed, not as a silent pass and not as a failed job, because a 300-row pool from a 15-epoch model
says nothing about the method. Outside a smoke the escalation stays a stop and still fails the
check. The diabetes_UCI and BRFSS Phase-1 smokes were resubmitted on 2026-10-24 and cancelled the
same day (jobs 42752-42760, 42763-42771, nothing past `prepare` ran): neither dataset passes Gate 1
(Q13), so re-proving a chain on them would only have delayed the real Adult runs. **B5's dataset
scope is Adult.**

**The one link a smoke cannot exercise, covered on the CPU instead.** A smoke passes C its grid
point as explicit flags, so the real handoff -- `assoc.tune` writes `tuning_selection.json` on
seed 0 and every seed's C reads its three numbers back out -- never runs inside a smoke chain. It
is now walked end to end without a GPU by `tests/test_tuning_handoff.py` (8 tests):
`tune.select` -> `tune.selection_payload` -> a file -> `calibrate.selected_grid_point` ->
`calibrate.resolve_grid_point` -> the numbers handed to the trainer, plus the refusal when no
selection and no flags exist, plus both pipeline ends (a real `train_C` command carries no grid
flags; a smoke carries all three). Writing it found that C's manifest recorded
`grid_point_source` as the bare filename, because nothing stamped the path it had read; it now
records the file.

**A smoke must not write into the committed tree.** The first Phase-2 smoke wrote
`results/ar/adult/phase2/lever_check.{json,md}` from a 300-row pool. Those files were deleted, and
`assoc/paths.py` now has `phase2_results_dir(card, smoke=...)`, which `lever_check`, `posthoc` and
`gonogo` all use: with `--smoke` their outputs go to `runs/<d>/smoke/results/`. The `git status`
check in `assoc.b5_checks` is what caught it. The checker itself kept one hardcoded
`results/ar/<d>/phase2/lever_check.json` from before that change, so on a smoke run it reported the
lever check as missing; it now reads the same `phase2_results` directory it already computes
(2026-10-24).

**Wall times worth keeping** (SMOKE; only the shapes transfer). A at 15 epochs took 587 s, so S32's
50 epochs are roughly 30 min per seed; B at 1 epoch took 230 s inside the script. The CPU side is
the slow half: one `score` job took 2,032 s and `gate2` 2,138 s at seed 0 with four 200-row tables,
because the cost is the six §7.3 utility models on the 9,045-row test split plus the floor's 1,000
rows. The `--time` limits were raised from those measurements (`score` 5 h, `gate2` and `gonogo`
10 h, `lever` and `d123` 3 h); the GPU jobs' limits stay as estimated and their `--cpus-per-task`
was lowered to 4, because a one-process GPU job that asks for 8 CPUs waits behind a busy node.

**The two B blockers the smoke found, both now decided and in (Q14, Q15).** `DPOFeatureAndTarget.py` crashes while
building its Type I/II pairs, on the first row:

```
File "DPOFeatureAndTarget.py", line 242, in create_perturbed_dataset
    new_quantile = np.random.choice(other_quantiles)
ValueError: 'a' cannot be empty unless no samples are taken
```

Cause, measured on the real SMOTE-augmented frames (`pd.qcut(col, Q=10, duplicates='drop')`):

| Dataset | Seed | Numeric columns that collapse to **one** quantile bin |
|---|---|---|
| adult | 0 | `capital-gain` (310 distinct values), `capital-loss` (245) |
| adult | 1 | `capital-loss` (185); `capital-gain` gets 2 bins |
| adult | 2 | `capital-gain` (311), `capital-loss` (248) |
| diabetes_UCI | 0/1/2 | none |
| BRFSS | 0/1/2 | none |

With one bin, `other_quantiles` is empty after the current quantile is removed and
`np.random.choice` raises. Both columns are over 90% zeros, so the quantile edges collapse at any
Q. The crash therefore hits **every Adult seed**, at pair construction, before the first optimiser
step: epochs and batch size are irrelevant, so a full 50-epoch B run fails identically.

The same function has a **second** degenerate case, found by the diabetes_UCI smoke: its
categorical branch (line 220) calls `np.random.choice(other_values)` on the values of a column
other than the current one, and a **constant** column has none. diabetes_UCI's drug columns are
constant in the augmented frame at 8 / 7 / 8 columns for seeds 0 / 1 / 2 (`chlorpropamide`,
`acetohexamide`, `troglitazone`, `tolazamide`, ...), so B crashes there too, at line 220 instead of
line 242. Vanilla guards this case in its target-only branch (`if len(other_values) > 0`) and not
in the correlation branch. BRFSS has neither degenerate column and got through pair building into
training (Q15). So the blocker is **two one-line degenerate cases in one vanilla function**, not an
Adult peculiarity: whatever is decided has to cover both, and option (c) -- dropping the offending
columns from a card -- would have to be repeated for every dataset. It is
reached because this protocol uses all 15 UCI columns (S01); the authors' own prepared
`data/adult.csv` drops `fnlwgt`, `capital-gain` and `capital-loss` (§4.1), which is why the public
code never met it. Adult is the only runnable dataset (Q13), so **Phase 1 cannot proceed until this
is decided**; the fix would change a protected vanilla file, which is a stop-and-ask (CLAUDE.md).

**One guard added to our own code (not vanilla).** `assoc/utility.py` raised
`ValueError: Found array with 0 sample(s)` when a table had no usable row, because the §7.3
preprocessing was fitted before the single-class branch was reached. A table with no row is the
degenerate case §7.3 already covers with "NaN plus a flag", so the preprocessing is now built only
when a model will be fitted, and an empty table returns NaN metrics with the flag "the training
table has no row with a label the card lists". No metric value changed; the 1-epoch smoke needed it
because such a model parses almost nothing.

### 2.11 Adult Phase 1, seed 0 (ACTUAL, the first real run; 2026-10-25)

The first run of the real experiment, submitted with
`./slurm/ar/run_phase1.sh --dataset adult --seeds 0` from `docs/ar/RUNBOOK.md`. Every number here
is ACTUAL: a GReaT/ReTabSyn run on `dgx-v100-01`, scored against the held-out test split.

**Gate 2's verdict: `STOP: precondition failed`** (`docs/ar/adult/gate2.md`,
`results/ar/adult/gate2.json`). Two of §9.1's preconditions fail:

- B/model seed 0: parse-failure rate **0.8005**, not below 0.05 (S55)
- B/default seed 0: parse-failure rate **0.6343**, not below 0.05

§9.1 says to stop and report without interpreting calibration, so the evaluator did not evaluate
the §9.2 conditions. Utility sanity passed (A 0.799325, B 0.815788, well inside the 0.01 band) and
all four tables verified at exactly 10,000 rows: the stop is about **how the rows had to be
obtained**, not about the tables being short.

| table | rows | sequences generated | parse-failure rate |
|---|---|---|---|
| A/model | 10,000 | ~10,500 | 0.0439 |
| A/default | 10,000 | ~10,100 | 0.0054 |
| B/model | 10,000 | ~50,000 | **0.8005** |
| B/default | 10,000 | 27,400 | **0.6343** |

B's 10,000 rows are therefore a heavily selected subset -- the rows the model happened to write
well -- which is exactly the situation the precondition exists to catch. The dominant failure
reason is `missing_columns` (36,210 of B/model's failures): the model stops before all 15 columns
are written.

**Metrics, target rules, recomputed by the evaluator from the saved tables** (reported, not
interpreted; the precondition failure means the A-vs-B comparison is not admissible):

| setting | table | wMAE | exaggeration | exception retention | hardening |
|---|---|---|---|---|---|
| model | floor | 0.0295 | 0.0119 | 1.0152 | 0.0000 |
| model | A | 0.0357 | 0.0156 | 0.9547 | 0.0000 |
| model | B | 0.1320 | 0.1127 | 0.3453 | 0.1143 |
| default | A | 0.0861 | 0.0743 | 0.5451 | 0.0571 |
| default | B | 0.1634 | 0.1469 | 0.0813 | 0.4286 |

**B's training itself was healthy**, which is what makes the sampler result worth reporting:
exit 0 in 7 min 13 s, loss 1.0529 -> 0.2309, `rewards/margins` 0.7466 -> 4.4872 rising, no NaN. The
Q14 guard fired **816** times (`capital-gain` 420, `capital-loss` 396, 0 categorical) with 397
identical pairs of which 67 are quirk #2 -- every count identical to the read-only CPU measurement
of §4.3, which is the proof that the guard is deterministic.

**Wall times (ACTUAL, the real sizes), for tightening `JOB_MINUTES`:** `train_A` 33 min 23 s
(50 epochs), `train_B` 7 min 13 s, `sample A/model` 5 min 16 s, `sample A/default` 5 min 18 s,
`sample B/model` 25 min 39 s, `sample B/default` 16 min 15 s, `score` 46 min, `gate2` 60 min. Every
limit held with room: `score` used 15% of its 5 h and `gate2` 10% of its 10 h.

**Chain check: 21 of 23** (`runs/adult/b5_checks_phase1.json`). The two that do not pass are the
`gate2` job's exit 1, which is how the evaluator signals a verdict that is not GO, and `git status`,
which saw the verdict files before they were committed.

**Four bugs in our own code, found by the first real run and all fixed with tests.** None touched a
protocol setting, a threshold or a vanilla file:

1. **B's GPU guard was too lax.** Job 42774 passed a 12 GB check on a device holding another user's
   process with 16,187 MiB free, then OOMed: B needs about 16 GB (it held 14.75 GiB and asked for
   1.23 GiB more). The guard is now 20 GB, so a shared device makes the job exit 75 without
   training instead of crashing inside torch.
2. **The row parser and the frame builder disagreed.** `parse_text` accepted a numeric cell whenever
   `float()` could read it, and `float("4E2106")` is `inf`; `typed_frame` uses `pd.to_numeric`,
   which refuses it. Job 42909 collected all 10,000 rows and then died building `samples.csv`. A row
   is now valid only when every numeric column is **finite**, which puts such values in
   `numeric_unparsable` (§7.6). It surfaced on B because B's model emits far more malformed
   numerics than A's. The three tables already finished were checked cell by cell and hold no
   non-finite value, so the stricter rule would have accepted exactly the same rows.
3. **A finished GPU step still demanded a GPU.** The job scripts check the device before Python
   reaches its "already has DONE" check, so on a resubmitted chain `train_B` failed 75 with nothing
   left to do (job 42926) and left everything behind it `DependencyNeverSatisfied`. `assoc.plan`
   gained a `done` mode and every GPU script now asks it first; `train_B` then skipped in 7 s.
4. **Scoring one seed truncated a committed table.** `commit_floor` wrote only the seeds it had just
   scored, so scoring seed 0 -- which the runbook recommends doing first -- rewrote
   `results/ar/adult/phase1/floor_and_real/summary.{csv,md}` with a single row and dropped the
   seed-1 and seed-2 rows. The per-seed JSONs are the record and survived; the summary is now
   derived from every seed on disk, and the regenerated file is byte-identical to the committed one.

**What was not run:** Adult seeds 1 and 2, and all of Phase 2 (which §10 allows only after a GO).

### 2.12 Why B's parse-failure rate is 0.80: vanilla quirk #1 erodes the ", " separator (ACTUAL models, CPU probe; 2026-10-25)

§2.11 recorded the rate. This section records the cause, measured on the two seed-0 models
themselves. It is a **diagnosis, not a protocol number**: nothing here changes a setting, a
threshold or the Gate 2 verdict.

**The failure is a format collapse, not a content problem.** 92% of B/model's failures
(37,037 of 40,130) are `missing_columns`, and the saved examples show the separator gone:
`fnlwgt is 225142education is Some-college`, `education-num is 10marital-status is Never-married`.
The parser then reads two fields as one and the row is short.

| table | sequences generated | failures | rate | dominant mode |
|---|---|---|---|---|
| A/model | 10,500 | 459 | 0.0439 | missing_columns 437 |
| A/default | 10,100 | 54 | 0.0054 | missing_columns 54 |
| B/model | 50,200 | 40,130 | 0.8005 | missing_columns 37,037 |
| B/default | 27,400 | 17,342 | 0.6343 | missing_columns 15,062 |

A and B share the sampler, the generation config, the parser and the prompt. The only difference
between them is the DPO stage, so the stage is the cause.

**The probe.** 100 real seed-0 training rows (`runs/adult/data/s0/adult_n1000_s0.csv`) were written
as GReaT writes them (`", ".join("%s is %s")`, `be_great/great_dataset.py:64`), teacher-forced
through each model on the CPU, and the probability each model puts on the separator comma was read
off at every column boundary (1,500 boundaries per model).

| | A (vanilla GReaT) | B (A + ReTabSyn DPO) |
|---|---|---|
| mean P(",") at a boundary | 0.9333 | 0.7238 |
| median | 1.0000 | 0.9177 |
| "," is the top-1 token | 1,400 / 1,500 (93.3%) | 1,169 / 1,500 (77.9%) |
| boundaries with P(",") < 0.1 | 100 | 194 |

A's 100 misses are the one boundary per row where the row really ends and `<|endoftext|>` wins, so
A is right at **1,400 of 1,400** real boundaries. B's extra 231 misses prefer the **next column
name** instead: `f` (fnlwgt) 91, `work` (workclass) 84, `mar` 23, `education` 17, `occup` 3.

**Broken down by boundary, the loss is front-loaded** (mean P(","), same 100 rows):

| boundary | A | B |
|---|---|---|
| age → workclass | 1.000 | **0.142** |
| workclass → fnlwgt | 1.000 | **0.219** |
| fnlwgt → education | 1.000 | 0.664 |
| education → education-num | 1.000 | 0.906 |
| education-num → marital-status | 1.000 | 0.701 |
| marital-status → occupation | 1.000 | 0.719 |
| occupation → relationship | 1.000 | 0.968 |
| relationship → race | 1.000 | 0.922 |
| race → sex | 1.000 | 0.981 |
| sex → capital-gain | 1.000 | 0.957 |
| capital-gain → capital-loss | 1.000 | 0.993 |
| capital-loss → hours-per-week | 1.000 | 0.987 |
| hours-per-week → native-country | 1.000 | 0.975 |
| native-country → income | 1.000 | **0.712** |

**The mechanism is vanilla quirk #1** (§4.3; audit §8.2 #1). `create_perturbed_dataset` builds a
pair as `prompt = ", ".join(... for columns[:min_perturbed_idx])` and
`chosen = ", ".join(... for columns[min_perturbed_idx:])` (`DPOFeatureAndTarget.py:316-332`), and
TRL concatenates the two with nothing between them. Every DPO example therefore teaches the model
that at that junction the token after a value is the **next column name**, not `", "`. DPO raises
the chosen sequence's likelihood, so it raises exactly that. The junction sits at
`min_perturbed_idx`, the smaller of the two perturbed column indices (two pairs per row, quirk #5),
which skews to the first columns -- and Type I pairs put it just before the target column `income`.
The measured profile is that distribution: deepest after columns 1 and 2, a second dip before
`income`, near-intact in the middle.

At sampling time nothing teacher-forces the comma back in, so B drops it early in the row, the row
loses columns, and four rows in five are discarded.

**Our C does not have this bug.** `assoc/calibrate.py:86,90` appends the comma to the prompt on
purpose, with the quirk named in the comment. So a Phase-2 comparison of B against C would compare
a model that keeps quirk #1 with one that does not, and part of any difference would be formatting
rather than calibration. That is the open decision recorded as Q16 (§6).

**What this does not say.** It does not say whether B distorts association rules. The 10,000 B rows
that survived are the 20% the parser accepted, which is not a random subsample, so B's metrics in
§2.11 are confounded by that selection -- which is why §9.1 refuses to interpret them and why the
verdict is `STOP: precondition failed`.

**Reproducing it.** Two short CPU scripts, written this session and kept out of the package because
they hardcode Adult paths and would fail the G1 literal scan: the per-model probe and the
per-boundary breakdown. If the finding goes into the report they should become one generic
`assoc/` entry point driven by the card, with tests. Models probed:
`runs/adult/phase1/s0/A/trained_base_gpt2_adult_n1000_s0_0` and `runs/adult/phase1/s0/B/model`.

### 2.13 Adult Phase 1, seed 0, with the separator flag (ACTUAL; 2026-10-26)

The Q16 flag was added and B retrained on the same seed 0, same data, same rules,
same floor and the same A. Only the junction changed. Jobs 42981-42989; the earlier
run's B is archived under `runs/adult/phase1/s0/B_quirk1` with a README.

**Verdict: `STOP: precondition failed`** again, but on one table and by a small
margin (`docs/ar/adult/gate2.md`, `results/ar/adult/gate2.json`).

**The fix worked.** Parse-failure rate, before and after:

| table | with quirk #1 | with the separator | A, for scale |
|---|---|---|---|
| B/model | 0.8005 | **0.0707** | 0.0439 |
| B/default | 0.6343 | **0.0465** (passes) | 0.0054 |

The separator probe (§2.12's method, re-run on the new model) shows the mechanism
repaired, not merely the symptom:

| boundary | A | B with quirk #1 | B with the flag |
|---|---|---|---|
| age → workclass | 1.000 | 0.142 | **0.940** |
| workclass → fnlwgt | 1.000 | 0.219 | **1.000** |
| fnlwgt → education | 1.000 | 0.664 | **0.969** |
| native-country → income | 1.000 | 0.712 | **1.000** |
| (all others) | 1.000 | 0.701-0.993 | 0.999-1.000 |

`missing_columns` failures fell from 37,037 to 138.

**What is left is a different effect, and it is not a formatting bug.** B/model's
remaining failures are 623 `numeric_unparsable` against 138 `missing_columns`; A/model's
are 22 and 437. The saved examples are all malformed numbers in one column:
`fnlwgt is 370160 (not-in-family,`, `fnlwgt is 293522 General,`, `fnlwgt is 216-216,`.

A per-column value probe (teacher-forcing 100 real rows, mean probability on the value
tokens; the same CPU method as §2.12, covering 11 of the 14 columns -- `age`,
`education-num` and `hours-per-week` did not match cleanly and are absent) locates it:

| column | A | B with the flag | change |
|---|---|---|---|
| capital-loss | 0.980 | 0.617 | **−0.363** |
| fnlwgt | 0.429 | 0.318 | **−0.112** |
| capital-gain | 0.588 | 0.577 | −0.011 |
| workclass, education, marital-status, occupation, relationship, race, native-country, income | 0.958-1.000 | 0.969-1.000 | −0.001 to +0.012 |

Only the numeric columns move, and the two that move are `capital-loss` and `fnlwgt`.
These are the same columns the experiment already knew were awkward: `capital-gain` and
`capital-loss` are the point-mass columns the Q14 guard fires on (816 firings at seed 0),
and `fnlwgt`, `capital-gain` and `capital-loss` are exactly the three the authors' own
prepared Adult file drops (audit `markdowns/main_repo_audit.md:359`) while S01 keeps all
15. So the residual is a property of ReTabSyn's DPO on high-entropy and point-mass
numeric columns, not a defect in our code. It is a finding for the report, not a bug to
fix, and **no column may be dropped and no threshold moved now**: both would be changes
made after seeing a result (§13 G9, CLAUDE.md).

**Metrics (not interpretable: a precondition failed).** Recorded for the report only.

| setting | table | wMAE | exaggeration | retention | hardening | n_rules |
|---|---|---|---|---|---|---|
| model | floor | 0.0295 | 0.0119 | 1.0152 | 0.0000 | 67 |
| model | A | 0.0357 | 0.0156 | 0.9547 | 0.0000 | 67 |
| model | B | 0.1393 | 0.0297 | 0.7914 | 0.0909 | 65 |
| default | A | 0.0861 | 0.0743 | 0.5451 | 0.0571 | 67 |
| default | B | 0.1579 | 0.0562 | 0.4669 | 0.2000 | 67 |

B's exception retention rose from 0.3453 (quirk #1) to 0.7914, and its two dropped rules
(65 of 67) are rules whose region the table never shows. Utility sanity passed: A 0.7993,
B 0.8251.

**Wall times (ACTUAL).** train_B 7:37 (was 7:13), sample B/model 5:25 (was 25:39),
B/default 5:06 (was 16:15), score 24:58 (was 46 min), gate2 55:44. B's sampling is about
five times faster because it no longer discards four rows in five. Chain check 21 of 23
(`runs/adult/b5_checks_phase1.json`); the two are gate2's exit 1 for a non-GO verdict and
the git status taken before this commit.

**One failed attempt, retried once.** Jobs 42966-42974: `train_B` exited 75 after 9 s
because SLURM assigned it device 2, which had 16,185 MiB free against the 20,000 MiB
guard, while nine of the sixteen devices had over 28,000 MiB free. The guard was right --
the same device gave job 42774 a CUDA OOM. Resubmitted once per CLAUDE.md; the second
submission drew a usable device.

### 2.14 B's batch split, and a disk cleanup (2026-10-26)

**S34's effective batch of 64 is now run as 16 x 4 accumulation steps, not 32 x 2.**
Nothing about S34 changes: the effective batch is still 64 and the optimiser step is the
same up to floating point. Only the peak memory changes.

Why: B at 32 x 2 needs about 16 GiB, and SLURM repeatedly assigned `train_B` device 2 of
`dgx-v100-01`, which has another user's process on it and only 16,185 MiB free. Three B
jobs died there in a row (42968, 42992, 43001), each in about 9 s at the guard, while
devices 14 and 15 sat with over 32,000 MiB free. The guard was right, not conservative:
job 42774 took a CUDA OOM at exactly that much free memory. Splitting the batch four
ways roughly halves the peak, so B fits on any device; the `train_B` guard is lowered
from 20,000 to 15,000 MiB to match. Q15's decision of 2026-10-13 approved the mechanism
(accumulation, S34 preserved); this is a finer split of it, recorded here.

All three seeds are retrained at 16 x 4 so that every seed is formed identically. The
32 x 2 seed-0 run is kept as `runs/adult/phase1/s0/B_sep_bs32` with a README; its
numbers are §2.13's and stand as measured, but they are superseded.

**Disk.** `runs/` went from 22 GB to 4.9 GB, and the volume from 65% to 59% full
(83 GB free). Nothing in `results/` or git was touched; `runs/` is git-ignored. Removed:
seven 949 MB `optimizer.pt` files (Adam state that nothing here ever resumes from),
`runs/adult/smoke` (6.1 GB; B5's results are recorded in §2.10 and its checks JSON), and
the model weights under `runs/env_check`, `runs/diabetes_UCI` and `runs/BRFSS` (8 GB;
those checks and Gate 1 results are recorded in §2.7-§2.9, `results/ar/` and the
`b3_checks`/`b4_checks` JSONs, all of which survive). Kept in full: both B archives with
their weights, every manifest, every log, and the live Phase-1 tree.

### 2.15 Adult Phase 1 complete, three seeds (ACTUAL; 2026-10-26)

All three seeds trained, sampled and scored at 16 x 4, and Gate 2 recomputed over
seeds 0, 1 and 2 in one pass (`docs/ar/adult/gate2.md`, `results/ar/adult/gate2.json`).
Earlier per-seed Gate 2 jobs each overwrote that report; the committed one is the
three-seed verdict.

**Gate 2: STOP, precondition failed.** All six B arms breach S55's 0.05 parse ceiling
(0.0521 to 0.1454). The threshold is pre-registered (`phase1-prereg-adult`) and does
not move.

**The measured result, target rules, model setting** (from
`runs/adult/phase1/scores/*/summary.json`):

| metric | arm | s0 | s1 | s2 |
|---|---|---|---|---|
| wMAE | floor | 0.0295 | 0.0348 | 0.0393 |
| wMAE | A | 0.0357 | 0.0497 | 0.0450 |
| wMAE | B | 0.1464 | 0.1377 | 0.0981 |
| hardening | A | 0.0000 | 0.0000 | 0.0000 |
| hardening | B | 0.1471 | 0.2439 | 0.0909 |

A tracks the floor on every seed; B is 2-4x worse with no overlap between the two
sets. A hardens no rule on any seed; B hardens 9-24% of them, so DPO makes rules
stricter than the real data rather than merely blurring them. On seed 0, B loses
rules outright: 66 of 67 survive in the model setting, 65 in default.

**The discard is not the cause** (`results/ar/adult/discard_bias_check.json`). Since B
breaches the parse gate, the objection is that discarding 5-15% of B's rows biases the
rule statistics. Spearman over all six B arms:

| | vs discard rate | vs hardening |
|---|---|---|
| wMAE | -0.03 | +0.83 |
| exception retention | -0.43 | -0.83 |

The distortion metrics predict each other, not the discard. Two checks settle it:

- Within seed 0, a 12x change in discard moved wMAE almost not at all: `B_quirk1`
  discards 0.8005 and scores 0.1320; the fixed run discards 0.0679 and scores 0.1464.
  The change is smaller than the spread between two runs at the *same* discard
  (`B_sep_bs32` 0.0707 -> 0.1393 versus 0.0679 -> 0.1464).
- `B_default_s0` discards *less* than `B_model_s0` (0.0521 versus 0.0679) yet retains
  far fewer exceptions (0.5009 versus 0.8209), the wrong direction for a filter
  artefact. The 3-point monotonicity seen in B/model alone does not survive adding
  the default arms.

Both the lost tail rows and the degraded numeric fields follow from one cause,
over-sharpening, which is why they move together and neither follows the discard.

**Prediction recorded before C's results exist.** The lever check passed without
escalation (`results/ar/adult/lever_check.md`, seed 0): mix share 0.4624 against the
0.50 escalation threshold. But the gap decomposes as no-Z 0.5215 (37 rules), mix
0.4624 (23 rules), within 0.0160 (7 rules). Among rules where a Z was found, the mix
term carries 97% of the weight; escalation was avoided only because the no-Z rules
dilute the share. Pairs on the consequent column cannot move a mix term (§6.1), so
**C can address at most the within plus no-Z portion, about 53.8% of B's weighted
gap**, even if calibration works perfectly. The mix rules are almost all one family:
`{sex=Male} -> {relationship=Husband}` with Z=marital-status, `{marital-status=
Married-civ-spouse} -> {sex=Male}` with Z=relationship, and so on. B has the
husband/wife/unmarried composition wrong, which drags all of those confidences
together.

**Phase 2 (C) is running on the exploratory path.** Gate 2 is not GO, so §10 refuses
Phase 2; the user asked for C anyway and `--exploratory` was used. Jobs 43048-43056,
seed 0 only. Every output is labelled EXPLORATORY and is not a §11 verdict;
`AR_PLAN_OK` still exports the honest `0`, and `gate2.json` is untouched.

### 2.16 Why post-hoc repair cannot fix B, and what raking's non-convergence shows (ACTUAL; 2026-10-26)

> **Corrected in §2.19.** The claim below that post-hoc repair is "structurally impossible" is wrong: once D3's rule metrics were scored, D3 brought target-rule wMAE to the floor and closed 53-83% of B's held-out gap on all three seeds. Only the 2-4 stuck rules per seed are unfixable. The efficiency costs below stand.

From Phase 2 seed 0's D1-D3 run (`results/ar/adult/phase2/posthoc.{json,md}`, job
43050, exit 0, 30 s). Label ACTUAL, EXPLORATORY (Gate 2 is not GO).

**The `tol` question is settled.** `configs/ar/rules.yaml` `rake.tol = 0.0001` is the
IPF **stopping rule**, not an acceptance criterion: `assoc/baselines.py:56` breaks out
of the sweep loop when the max deviation falls below `tol`, otherwise it runs all 200
`iters`. The final deviation is 0.008280, so the loop ran all 200 sweeps and **never
converged**. The report's wording ("must end within the tolerance") overstates what
the code enforces; the job is right to exit 0. Raising `iters` would not help, for the
reason below.

**Raking fails on exactly the rules the lever check flagged.** The eight largest
deviations are all the `marital-status` x `sex`/`relationship` family:

| deviation | rule |
|---|---|
| 0.00828 | `{age>=49.2, marital-status=Married-civ-spouse} -> {sex=Male}` |
| 0.00254 | `{marital-status=Married-civ-spouse} -> {sex=Male}` |
| 0.00208 | `{hours-per-week=40, marital-status=Married-civ-spouse} -> {sex=Male}` |
| 0.00190 | `{marital-status=Divorced} -> {sex=Female}` |

These overlap and constrain the same joint composition, so no single weight vector
satisfies them simultaneously. This is the same object as the lever check's mix share
of 0.4624 (§2.15), seen from a different direction.

**Four rules are stuck because B generated no counterexamples at all.** A rule is stuck
when its region has no rows with, or none without, the consequent. All four stuck rules
sit at pool confidence exactly 1.0000:

| real-data target | B's pool | rule |
|---|---|---|
| 0.9158 | 1.0000 | `{age=<26, sex=Female} -> {workclass=Private}` |
| 0.9355 | 1.0000 | `{marital-status=Married-civ-spouse, workclass=Self-emp-not-inc} -> {sex=Male}` |
| 0.9344 | 1.0000 | `{marital-status=Married-civ-spouse, sex=Female} -> {relationship=Wife}` |
| 0.6852 | 1.0000 | `{marital-status=Divorced, sex=Male} -> {relationship=Not-in-family}` |

The last is the sharpest result in the experiment so far: a rule that holds 68.5% of
the time in real data holds in **all** 168 of B's rows. DPO erased a 31.5% minority
outright. This is the hardening rate of §2.15 with its mechanism exposed.

**Consequence: post-hoc repair is structurally impossible here, not merely inefficient.**
No reweighting can return a region to 0.6852 when 100% of its rows are on one side; the
rows to up-weight do not exist. That is why the efficiency numbers collapse:

| table | rows | efficiency |
|---|---|---|
| D1 (hard filter) | 10000 | keep rate 0.9957 |
| D2 (rejection) | **174** | acceptance 0.0058, 172 pool rows per kept row -- cannot fill a table |
| D3 (resampling) | 10000 | ESS fraction 0.1403, duplicate share 0.2671 |

D2 cannot produce a 10,000-row table from a 30,000-row pool. D3 produces one only by
duplicating 27% of it down to an effective 1,403 rows. **This is the argument for
training-time calibration**: the damage DPO does is the removal of rows from the
distribution, and only a method that changes what is generated can undo it. The D arms
were nearly dropped from the design as uninteresting; they turn out to carry this point.

### 2.17 Seeds 1 and 2 replicate §2.16, and C's predicted ceiling is revised upward (ACTUAL; 2026-10-26)

Jobs 43057-43059, all exit 0. Still before any C result exists.

**The lever check passes on every seed, and seed 0 was the worst case.**

| seed | rules | within | mix | no Z | mix share | escalate |
|---|---|---|---|---|---|---|
| 0 | 67 | 0.0160 | 0.4624 | 0.5215 | 0.4624 | False |
| 1 | 88 | 0.0149 | 0.3826 | 0.6025 | 0.3826 | False |
| 2 | 97 | 0.0362 | 0.2489 | 0.7149 | 0.2489 | False |

**This revises the prediction in §2.15.** That number, "C can close at most about 53.8%
of B's weighted gap", was computed on seed 0 alone, which was the only seed scored at
the time. The reachable portion is within + no-Z, and it differs materially by seed:

| seed | 0 | 1 | 2 | mean |
|---|---|---|---|---|
| C's ceiling | 0.5375 | 0.6174 | 0.7511 | 0.6353 |

So the standing prediction is **54%, 62% and 75% per seed, mean 64%**, not a flat 54%.
The direction of the §2.15 claim is unchanged -- a large part of B's gap is structurally
out of the lever's reach on every seed -- but the size was understated by generalising
one seed. Recorded before C's scores exist, as the original was.

**D1-D3 replicate closely.**

| seed | D2 rows | D2 acceptance | D3 ESS | D3 duplicates | stuck | rake max dev |
|---|---|---|---|---|---|---|
| 0 | 174 | 0.0058 | 0.1403 | 0.2671 | 4 | 0.0083 |
| 1 | 149 | 0.0050 | 0.1376 | 0.2759 | 2 | 0.0400 |
| 2 | 165 | 0.0055 | 0.1764 | 0.2681 | 3 | 0.0254 |

D2 fails to fill a table on all three seeds (149-174 rows from a 30,000-row pool).
Raking fails to converge on all three, and by a wider margin on seeds 1 and 2 than on
seed 0. Every stuck rule on every seed sits at pool confidence exactly 1.0000:

| seed | real | B | rule |
|---|---|---|---|
| 1 | 0.9697 | 1.0000 | `{married, occupation=Transport-moving} -> {relationship=Husband}` |
| 1 | 0.9032 | 1.0000 | `{married, workclass=Local-gov} -> {relationship=Husband}` |
| 2 | 0.9737 | 1.0000 | `{married, occupation=Craft-repair} -> {relationship=Husband}` |
| 2 | 0.9375 | 1.0000 | `{married, workclass=Self-emp-not-inc} -> {relationship=Husband}` |
| 2 | 0.9667 | 1.0000 | `{married, race=Black} -> {relationship=Husband}` |

**One qualification on §2.16's headline.** Seed 0's
`{divorced, sex=Male} -> {relationship=Not-in-family}`, 0.6852 collapsing to 1.0000, is
the most extreme single case in the experiment, not a typical one: seeds 1 and 2's stuck
rules start from 0.90-0.97. What replicates universally is the *collapse to exactly
1.0000*, not the size of the drop. §2.16 should be read that way.

### 2.18 Calibration does not work on Adult, and why (ACTUAL; 2026-10-26)

> **Corrected in §2.19.** The mechanism offered at the end of this section (deleted support) does not explain C: C moves collapsed regions *more* than ordinary ones. The supported explanation, and a version of C that works, are in §2.19.

From the Phase-2 tuning grid, job 43073, seed 0. Four of six points completed before
the grid was cut (below). Every number is from
`runs/adult/phase2/s0/tuning/*/tuning_point.json`, backed up in the session scratchpad
since the folder is recomputed on each run.

| point | wMAE | signed error | utility | train_loss |
|---|---|---|---|---|
| lr 1e-6, ep 1 | 0.1439 | +0.0480 | 0.8551 | 0.509 |
| lr 1e-6, ep 3 | 0.1498 | +0.0395 | 0.8580 | 0.470 |
| lr 1e-5, ep 1 | 0.1436 | +0.0490 | 0.8567 | 0.695 |
| lr 1e-5, ep 3 | 0.1582 | +0.0407 | 0.8556 | 0.637 |
| B baseline | ~0.1464 | | 0.8206 | |

**No point improves on B.** A is 0.0357 and the floor 0.0295, so C is not approaching
either. Utility is fine throughout (0.855-0.858, above both A's 0.794 and B's 0.821),
so the `utility_guard` never binds: this is not a rules-versus-utility trade-off.

**More calibration makes rule fidelity worse.** At both learning rates, 3 epochs is
worse than 1 (0.1498 > 0.1439; 0.1582 > 0.1436) while the *signed* error falls
(+0.0480 -> +0.0395; +0.0490 -> +0.0407). The mean bias is being corrected while the
per-rule error grows: the lever moves rules as a group, not each to its own target.

**Per-rule diagnosis** (B/model seed 0 against the lr 1e-5 ep 1 point, 66 shared rules):

| | |
|---|---|
| mean move each rule needed | 0.1467 |
| mean move C actually made | 0.0392 (27% of it) |
| rules moved in the right direction | 24 / 66 (below chance) |
| corr(needed move, actual move) | +0.41 |

So the lever is both too weak and badly aimed. That explains the epoch trend: more
training raises the magnitude without fixing the aim, so bigger moves land wrong more
often. The most likely cause is **rule interference** -- 67 target rules over heavily
overlapping regions (`marital-status=Married-civ-spouse` appears in a dozen), one set
of token probabilities, and only 1,213 pairs (~18 per rule) to separate them. Moving
one rule drags its neighbours.

**This falsifies the prediction recorded in §2.15 and §2.17.** That prediction was that
C would fix the no-Z rules and fail on the mix rules, with a ceiling from the lever
decomposition. The measured split is the other way round:

| class | n | mean err B | mean err C |
|---|---|---|---|
| mix | 22 | 0.1446 | 0.1410 (better) |
| no Z | 37 | 0.1636 | 0.1722 (worse) |
| within | 7 | 0.0632 | 0.0529 (better) |

The lever-check decomposition did not predict where C would succeed. The prediction
stands as made and is wrong; it is not edited, only corrected here. One caveat on the
+0.41 correlation: its largest single contributor is
`{sex=Male, workclass=Self-emp-not-inc} -> {relationship=Husband}`, where B is 0.000
and C is 1.000 against a target of 0.671 -- a tiny region flipping extreme to extreme,
not calibration working. The true aim is likely worse than +0.41.

**lr 1.0e-4 diverges and was removed from the grid (S74 deviation).** Its training loss
is 2.112 against 0.47-0.70 at every other point, and its sample produced **0 valid rows
in 331,000 sequences**, 100% `missing_columns`. The model loses the ability to emit a
parseable row at all. A point that emits no row cannot be scored and is not a
hyperparameter candidate, so the grid is now `[1.0e-6, 1.0e-5]` x `[1, 3]` x `[16]`,
four points. The user authorised this on 2026-10-26 after being shown the collapse and
the three options. The removal is recorded here and in both configs; no threshold moved
and no result was reinterpreted. The divergence is itself a finding: **the usable
learning-rate window is empty** -- 1e-6 and 1e-5 are too weak to move the rules, 1e-4
destroys the model, and there is nothing in between.

**Mechanism, consistent with §2.16.** B's damage is deleted support, not mis-weighting:
whole regions collapsed to exactly 1.0000 with no counterexamples generated. Token-level
calibration adjusts probabilities over what the model can already produce, so it cannot
restore rows of zero probability -- the same reason D2 and D3 fail. This also matches
the abandoned FD branch's post-mortem ("DPO suppresses already-negligible negatives,
leaks mass to untrained tokens"): two independent branches, one mechanism.

**Untried levers**, none attempted, all of which would change binding settings and need
the user: `beta` (1.0) and `lambda_reg` (0.1) were never tuned -- the grid varied only
learning rate, epochs and batch -- and widening the KL anchor is the standard response
to an empty learning-rate window; more pairs per rule; calibrating from A rather than B.

### 2.19 C-joint: calibration DPO on whole rows works on two seeds of three (ACTUAL, EXPLORATORY; 2026-10-26)

All numbers: `results/ar/adult/diagnostic/cjoint/summary.json`, derived from
`runs/adult/phase1/scores/*_s{0,1,2}/` and `runs/adult/diagnostic/Cjoint_s{0,1,2}/`; the exact
scripts are in `results/ar/adult/diagnostic/cjoint/scripts/`. EXPLORATORY twice over: Gate 2 is not
GO, and the method was designed after seeing C fail and D3 succeed. The pass bar and the two
training points were committed before the first C-joint run (`1e009c3`), and seeds 1 and 2 were run
with exactly those settings before any of their results existed, so they are the out-of-sample test.

**Why the original C fails.** C and D3 start from the same raking of B's pool. The raking weights
change two things: which value follows within a kind of row, and how many rows of each kind there are
(the composition, the lever check's "mix"). D3 applies both. C's single-column pairs, "given this
row, prefer value X over Y", can only express the first, since a DPO pair cannot change which rows
are prompts. It drops the part of the correction that §10.1 measured at 25-46% of B's gap and that
`research_spec.md` §6.1 warned pairs cannot move. Measured support: a noise control (two separately
trained B models differ on 4.6% of target rules, i.e. noise) shows C does change 23-38% of rules,
but its summed per-value push is wrong for half of `relationship`'s values (-304 on Husband, whose
marginal B already had right), and C continues B's drift (Wife 0.058 real, 0.172 B, 0.203 C).
Refuted along the way, each by its own test: rule-token conflict, deleted support, column-order
mismatch (95% of sampled rows follow one fixed column order -- a fact worth keeping), truncation by
EOS, and incoherent pairs (0 of 90 pairs contradict the stated sex).

**C-joint keeps the whole correction.** Same pool, rules, targets, raking and trainer as C; only the
pairs change. Each pair is two of B's own pool rows sharing the sampler's start prompt
`age is <a>,`; the row the raking weighted higher is chosen, with q = sigmoid(|log w_i - log w_j|),
capped at 3. At the DPO optimum (beta 1) pi is proportional to pi_B * w, D3's distribution, generated
by the model itself. The pair weights reproduce D3's on every seed (max deviation 0.008280 /
0.040024 / 0.025399, ESS 0.1403 / 0.1376 / 0.1764). 4,000 pairs per seed; lr 1e-5, beta 1.0,
lambda_reg 0.1, batch 16, 1 and 3 epochs.

**Scored (test side), model setting:**

| seed | metric | floor | A | B | C | D3 | C-joint 1 ep | C-joint 3 ep |
|---|---|---|---|---|---|---|---|---|
| 0 | target wMAE | 0.0295 | 0.0357 | 0.1464 | 0.1581 | 0.0343 | **0.0894** | **0.0907** |
| 0 | held-out wMAE | 0.0292 | 0.0363 | 0.1205 | 0.1167 | 0.0659 | **0.1115** | **0.1084** |
| 0 | utility | 0.8133 | 0.7993 | 0.8285 | 0.8308 | 0.8244 | **0.8288** | **0.8270** |
| 1 | target wMAE | 0.0348 | 0.0497 | 0.1377 | 0.1345 | 0.0344 | **0.0990** | **0.1061** |
| 1 | held-out wMAE | 0.0409 | 0.0470 | 0.1762 | 0.1709 | 0.0636 | **0.1266** | **0.1352** |
| 1 | utility | 0.8174 | 0.8115 | 0.8289 | 0.8357 | 0.8092 | **0.8239** | **0.8249** |
| 2 | target wMAE | 0.0393 | 0.0450 | 0.0981 | 0.0971 | 0.0387 | **0.0856** | **0.0874** |
| 2 | held-out wMAE | 0.0514 | 0.0617 | 0.1405 | 0.1354 | 0.0931 | **0.1112** | **0.1179** |
| 2 | utility | 0.8228 | 0.7944 | 0.8206 | 0.8183 | 0.8056 | **0.8185** | **0.8151** |

**Against the bar committed in advance** (training-side target wMAE below B - (B - A)/3, held-out
below B, parse failure below B):

| seed | bar | 1 ep | 3 ep | held-out < B | parse, B -> 1 ep / 3 ep | verdict |
|---|---|---|---|---|---|---|
| 0 | 0.1029 | 0.0856 | 0.0816 | yes, yes | 0.0679 -> 0.0367 / 0.0216 | **pass, both points** |
| 1 | 0.1011 | 0.0815 | 0.0907 | yes, yes | 0.1454 -> 0.0980 / 0.0505 | **pass, both points** |
| 2 | 0.0681 | 0.0746 | 0.0696 | yes, yes | 0.0868 -> 0.0479 / 0.0323 | **fail, both points** (19% and 30% of the gap closed, 33% needed) |

**Reading.** C-joint improves on B on every seed and both points, in target and held-out wMAE and in
parse failure, and beats the original C everywhere. On test-side target wMAE it closes 49% / 38% / 21%
of B's gap to the floor (1 epoch), on held-out rules 10% / 37% / 33%, and it keeps 101% / 71% / 92%
of DPO's utility gain over A. It meets the full pre-set bar on seeds 0 and 1 and narrowly misses it
on seed 2, where B was already closest to A; the bar is not moved. The mix is repaired directly: on
seed 0 Wife goes 0.172 -> 0.064 (real 0.058) and Male 0.583 -> 0.684 (real 0.662). Against D3, C-joint
fixes the rules less (D3 reaches the floor on target rules and closes 53-83% of the held-out gap) but
keeps more utility on every seed and is a model rather than a resampled table, so it has none of
D3's 27% duplicate rows. Exception retention on target rules falls on seed 0 (0.821 -> 0.627 /
0.698); it is not part of the bar and is reported, not explained away.

**What it is and is not.** It is evidence that training-time calibration can work on Adult when the
pairs carry the whole raking correction. It is not a §11 verdict, not a confirmed method (two of three
seeds pass a bar that was set for one), and not shown on any other dataset. The official go/no-go
(job 43106) evaluates the original C, not C-joint.

**Smaller corrections from this session.** "C halves hardening" was a seed-0 observation that does not
replicate (C 0.086 / 0.244 / 0.146 against B 0.147 / 0.244 / 0.091). §2.16's "structurally impossible"
and §2.18's deleted-support mechanism are corrected at the top of those sections.

### 2.20 The go/no-go on the original C, and beta 0.1 (ACTUAL; 2026-10-27)

**Go/no-go (job 43106): `STOP: precondition failed`** (`docs/ar/adult/phase2.md`,
`results/ar/adult/phase2/gonogo.json`). The same precondition as Gate 2: B's parse-failure rate is
above S55's 0.05 on every seed (0.0679 / 0.1454 / 0.0868), and so are C's (0.0649 / 0.1419 / 0.0772)
and D2/D3's, which inherit B's pool; D2 also has 149-174 rows instead of 10,000. No §11 outcome is
issued, as §9.1 requires. Nothing here is new: it follows from Gate 2.

**Beta 0.1 on the original C (job 43119, EXPLORATORY diagnostic, seed 0).** One point, identical to
the tuning's selected point except beta 0.1 instead of S72's 1.0 (config copy at
`runs/adult/diagnostic/scripts/phase2_beta0.1.yaml`; `configs/ar/phase2.yaml` untouched). On the
tuning's training-side metric: B 0.1353, C at beta 1.0 0.1436, **C at beta 0.1 0.3052**, more than twice
B's error; parse failure 0.0780. Lowering beta makes the single-column pairs push harder in the same
partly wrong directions (§2.19), as predicted before the run. So the original C's failure is one of
aim, not strength, and an untuned beta does not explain it.

### 2.21 C-joint survives its control, and its mechanism holds on two seeds (ACTUAL, EXPLORATORY; 2026-10-27)

Both checks were decided before they ran (`4a7a192`). Numbers:
`results/ar/adult/diagnostic/cjoint/coinflip_control.json` and `mix_check.json`.

**Coin-flip control (jobs 43147-43149).** C-joint's exact pairs on each seed -- same two rows, same
strength q (mean 0.6952 / 0.6767 / 0.7006) -- with the preferred row decided by a fair coin (49-50%
flipped), and the same training and sampling. Training-side target wMAE:

| seed | point | B | C-joint | coin-flip |
|---|---|---|---|---|
| 0 | 1 ep | 0.1353 | 0.0856 | 0.1335 |
| 0 | 3 ep | 0.1353 | 0.0816 | 0.1276 |
| 1 | 1 ep | 0.1304 | 0.0815 | 0.1240 |
| 1 | 3 ep | 0.1304 | 0.0907 | 0.1304 |
| 2 | 1 ep | 0.0838 | 0.0746 | 0.0858 |
| 2 | 3 ep | 0.0838 | 0.0696 | 0.0882 |

Mean improvement over B: control **0.0021** (1 ep) and **0.0011** (3 ep), against C-joint's 0.0359 and
the committed threshold of 0.0180 / 0.0179. **The criterion is met at both points: the gain comes from
the calibration weights, not from whole-row DPO on B's rows as such.** The test-side scores agree:
the control's target wMAE is 0.1453 / 0.1326 / 0.1001 (1 ep) against B's 0.1464 / 0.1377 / 0.0981 and
C-joint's 0.0894 / 0.0990 / 0.0856, and its held-out wMAE is 0.1142 / 0.1808 / 0.1490 against B's
0.1205 / 0.1762 / 0.1405, i.e. no better than B.

**Mix check (CPU).** The lever-check split on every table, Z from the training rows. Weighted mix error
as a share of B's: C-joint (1 ep) 36% / 65% / 117%, within error 180% / 92% / 99%; the original C
109% / 103% / 110%; D3 11% / 5% / 30%. C-joint repairs the composition where it is B's main error
(seeds 0 and 1). On seed 2, where B's mix error was about half as large and where C-joint missed its
bar, the mix error does not fall and the gain comes from rules with no determining column. Seed 0's
within error rises at 1 epoch (0.039 -> 0.070).

**Standing of C-joint after both checks.** The improvement is real and is caused by the calibration
information; the stated mechanism (repairing the composition) explains it on two seeds of three.
Still EXPLORATORY: designed after seeing Phase 2 results, Gate 2 not GO, Adult only, untuned.

### 2.22 Tuned C-joint: passes the bar on all three seeds, trading some utility (ACTUAL, EXPLORATORY; 2026-10-27)

Grid and rule fixed in `9c195fc`; selection in `results/ar/adult/diagnostic/cjoint/tuning.json`; fresh
runs and scores in `results/ar/adult/diagnostic/cjoint/tuned_summary.json`.

**Tuning (seed 0).** All 8 points sampled healthily and passed the utility guard. Training-side target
wMAE ranged 0.0557-0.0858; the untuned point reproduced (0.0858 against 0.0856 earlier). Selected:
**12,000 pairs, lr 3e-5, 1 epoch** (0.0557; utility on the training rows 0.8538 against B's 0.8540).

**The selected point trained fresh on every seed** (jobs 43171-43173; seed 0 is optimistic because it
chose the point):

| seed | target wMAE B / untuned / tuned | held-out B / untuned / tuned | utility A / B / tuned | training-side vs bar | parse |
|---|---|---|---|---|---|
| 0 | 0.1464 / 0.0894 / **0.0619** | 0.1205 / 0.1115 / **0.0848** | 0.7993 / 0.8285 / 0.8249 | 0.0563 < 0.1029 | 0.0191 |
| 1 | 0.1377 / 0.0990 / **0.0831** | 0.1762 / 0.1266 / **0.0896** | 0.8115 / 0.8289 / 0.8163 | 0.0669 < 0.1011 | 0.0267 |
| 2 | 0.0981 / 0.0856 / **0.0768** | 0.1405 / 0.1112 / 0.1143 | 0.7944 / 0.8206 / 0.8110 | 0.0649 < 0.0681 | 0.0176 |

**Passes the unchanged one-third bar on all three seeds** (seed 2 narrowly), with held-out wMAE below B's
and parse failure below B's everywhere, and below S55's 0.05 everywhere. Means over seeds:

| | target gap closed | held-out gap closed | DPO's utility gain kept |
|---|---|---|---|
| untuned C-joint | 36% | 26% | 88% |
| tuned C-joint | 54% | 44% | 59% |
| D3 | 99% | 65% | 38% |

Tuning moved C-joint along a trade-off rather than past it: more of the rules repaired, less of DPO's
utility gain kept (seed 1 keeps 28%: AUROC 0.8163 against B's 0.8289 and A's 0.8115). In absolute terms
tuned C-joint is 0.004 / 0.013 / 0.010 AUROC below B and above A on every seed. On seed 2's held-out
rules it is slightly worse than untuned (0.1143 against 0.1112). The tuned point has not yet had its own
coin-flip control; that comes next (decision log).

### 2.23 The tuned point's coin-flip control: most of its gain is the calibration, some is not (ACTUAL, EXPLORATORY; 2026-10-27)

Criterion committed in `65c63b0`; numbers in
`results/ar/adult/diagnostic/cjoint/tuned_coinflip_control.json` (jobs 43182-43184: the tuned point's
12,000 pairs per seed, preferred row by a fair coin, 49.5-50.0% flipped, same training and sampling).

Training-side target wMAE, B / tuned / coin-flip: 0.1353 / 0.0563 / 0.1208, 0.1304 / 0.0669 / 0.1172,
0.0838 / 0.0649 / 0.0790. Control mean improvement over B **0.0108** against the threshold **0.0269**:
**the criterion is met**, but unlike the untuned point's control (0.0021) this one is not near zero.

Each point beside its own control, means over seeds (test side, share of B's gap to the floor closed;
utility as the share of DPO's gain over A kept):

| | target | held-out | utility kept |
|---|---|---|---|
| untuned C-joint | 36% | 26% | 88% |
| its coin-flip control | 1% | -2% | 88% |
| tuned C-joint | 54% | 44% | 59% |
| its coin-flip control | 12% | 10% | 74% |

**Reading.** At the untuned point the whole gain is the calibration, and it costs no utility relative to
its matched control (88% against 88%). At the tuned point about 42 points of target and 34 points of
held-out repair come from the calibration information, while about 12 and 10 points come from training
harder on B's own rows at all; and part of the utility loss is that generic effect too (the control keeps
74%), the rest (74% -> 59%) goes with the calibration. So tuning buys real extra repair, but its headline
54% / 44% should be read as roughly 42% / 34% due to the calibration plus a smaller generic effect. Why
coin-flip pairs help at all at the stronger setting is not tested here.

### 2.24 C-joint becomes method C in the codebase (2026-10-28)

The user decided on 2026-10-28: keep mining the full confidence range (S22 0.5 floor, S29 window
unchanged) and report the >= 0.8 band separately for the mentor; make C-joint part of the codebase.

**Code.** `assoc/calibrate.py` gains `build_joint_pairs` and a pair-mode switch (`pairs.mode` in
`configs/ar/phase2.yaml`, S71): **joint** is the default, **single** is the original C, kept so its
committed runs can be reproduced. Joint mode rakes B's pool on every target rule exactly as D3 does
(no S76 noise gate), draws `pairs.n_pairs` = 12,000 pairs of pool rows sharing the start column's value,
chooses the heavier row and sets q = sigmoid(beta * min(|log w_i - log w_j|, lam_cap)); it refuses,
rather than degrades, when rows cannot share a start value or the weights are flat. `build_pairs_for_seed`
dispatches on the mode, so `assoc.calibrate` (C's training) and `assoc.tune` (its grid) both use it with
no other change. It records, per seed, the ESS fraction, the raking deviation, and the share of B's
rows generated in the card's column order. `assoc/tune.py` gains the sampling guard
(`tuning.max_sample_factor` = 3): a grid point that comes up short is recorded and never selected;
smoke runs, short by design, are exempt. The grid is C-joint's: lr {1e-5, 3e-5} x epochs {1, 3} x
batch {16}. Protocol S71, S73, S74, S76, §10.6 step 0 and §10.7 step 8 updated.

**Correctness.** `tests/test_cjoint.py` (13 tests): the builder's contract on a hand-made pool, and
that the codebase -- through `build_pairs_for_seed`, from B's real pools -- rebuilds the pairs that were
trained and scored **byte for byte** (sha256 equal) on seeds 0, 1, 2 at 4,000 pairs and on seed 0 at
12,000. Full suite: 553 passed. The G1 literal scan passes and the new code carries no dataset names.

**The original C's outputs are preserved, not deleted.** Its committed Phase-2 reports are copied to
`results/ar/adult/phase2/single/`; its run folders are renamed `runs/adult/phase2/s*/C_single`,
`runs/adult/phase2/s0/tuning_single` and `runs/adult/phase1/scores/C_single_{model,default}_s*`. Paths in
§2.15-§2.23 that name `C_model_s*`, `phase2/s*/C` or `phase2/tuning*.json` refer to the original C and now
live under those names. Adult's Phase 2 is then re-run end to end through the pipeline with the joint
C (`run_phase2.sh --exploratory`), as the integration's GPU check and Adult's official C-joint numbers.

### 2.25 The confidence-band report for the mentor (2026-10-28)

`python -m assoc.bands --dataset <d> [--thresholds 0.8]` writes `results/ar/<d>/confidence_bands.{json,md}`:
each finished score run's target and held-out wMAE split by the rule's frozen 1,000-row target t_k
(default: below and at-or-above 0.8), with the share of B's gap to the floor closed in each band. It is
a report beside the protocol, not a gate, and it re-scores nothing: it reads the per-rule tables the
score runs saved, so the test split is not read again. `tests/test_bands.py` checks the band arithmetic
and that on Adult's real score runs the full band reproduces every reported wMAE exactly. It is
dataset-generic (the G1 scan passes). The first Adult report is generated once the joint-C re-run
(§2.24) is scored; the post-hoc preview in `results/ar/adult/diagnostic/cjoint/confidence_bands.txt`
showed tuned C-joint closing 55-58% of B's gap on rules below 0.8 on every seed, and 99% / 46% / -54%
on rules at or above 0.8.

### 2.26 New datasets: the search, and a Gate-1 pre-check of two DRAFT cards (SMOKE; 2026-10-28)

**What a new dataset must have.** Gate 1 (S29) needs >= 20 validated soft rules with t in [0.6, 0.97] on
every seed, found on 500 rows and confirmed by Holm-corrected Fisher tests on the other 500. diabetes_UCI
(9 / 13 / 14) and BRFSS (12 at seed 0) failed it (§2.7). So the need is strong, frequent links between
categorical columns, plus at least a few thousand rows, a classification target, an open licence, and a
format the card reader supports (CSV, plain or inside a zip; a new card field is a stop-and-ask).

**ReTabSyn's own benchmark does not supply them.** Its datasets (arXiv 2603.10823, Table 1) are Adult,
Bean, Churn-Modelling, HTRU2, Indian Liver Patient, Obesity, Shoppers, Magic, Titanic and Wilt: apart from
Adult they are numeric-heavy, tiny, or (Obesity) 77% SMOTE-generated. Adult was the exception.

**Candidates found** (UCI unless stated): Bank Marketing (45,211 rows, 9 categorical, CC BY 4.0);
Mushroom (8,124, all 22 features categorical, CC BY 4.0, the standard association-rule benchmark);
Census-Income KDD (299,285, ~32 categorical, but the same census domain as Adult and shipped as a tar.gz
the reader cannot open); Default of Credit Card Clients (30,000, CC BY 4.0, but `.xls`, which the reader
does not support: a stop-and-ask); Hotel Booking Demand (119,390, rich categoricals, licence not
confirmed); IBM Telco Churn (7,043, but a fictional company).

**Pre-check (SMOKE, DRAFT cards, the project's own `prepare_data` and `mine_rules`).** Two DRAFT cards,
`configs/ar/datasets/bank.yaml` and `mushroom.yaml`, with every open decision marked DECIDE:

| dataset | seed | candidates | validated | hard | soft | target / held-out | Gate 1 count (>= 20) |
|---|---|---|---|---|---|---|---|
| bank | 0 / 1 / 2 | 866 / 819 / 855 | 195 / 192 / 191 | 10 / 17 / 18 | 185 / 175 / 173 | 88-63 / 77-61 / 85-57 | **154 / 133 / 146 PASS** |
| mushroom | 0 / 1 / 2 | 7139 / 6515 / 7143 | 4101 / 4000 / 4117 | ~1,500 | ~2,600 | 952-748 / 861-816 / 988-729 | **1936 / 1974 / 2066 PASS** |

These are SMOKE counts on DRAFT cards, not recorded Gate 1 verdicts: the cards still need the user's
decisions (bank: keep "unknown" as a category, drop the leaky `duration`; mushroom: drop `stalk-root`
for its 2,480 "?", and whether to map every one-letter code to its UCI word) and then CONFIRMED status.
Two things to weigh: mushroom has ~900 target rules per seed and a test split of only 1,625 rows, so it
will run slower and its per-rule truth is noisier; bank looks closest to Adult's scale.

**Fixed on the way (a bug in our code).** `assoc/data.py` formatted every typed numeric column, including
one already removed by `drop_columns`, so dropping a numeric column raised KeyError; no earlier card
dropped one. Now skipped, with a test. The G1 scan gained reasoned exceptions for ordinary words that are
also bank's columns or class (`job`, `default`, `no`, `previous`) where the other sense is meant; the
mushroom card maps its class codes to `edible` / `poisonous`, which also reads better for an LLM.

### 2.27 Bank: CONFIRMED, its smoke found two drop_columns bugs, and its Phase 1 starts (2026-10-28)

**Card.** The user accepted the recommended decisions on 2026-10-28 ("unknown" is a category; `duration`
is dropped, since UCI notes it is known only after the call and decides y) and the card became CONFIRMED
(`9d9cb44`). Profile: no flags, every type as the profiler proposes it, longest row 72 tokens, S42
`max_length` 94. Data prepared (45,211 clean rows, pool 36,168, test 9,043) and rules mined for real:
**Gate 1 154 / 133 / 146 PASS** (target / held-out rules 88/63, 77/61, 85/57).

**The Phase-1 smoke did its job.** Bank is the first card with a `drop_columns` entry, and the dropped
column was still in `Card.columns` and the type lists after data preparation. The first smoke (jobs
43268-43276) trained A and B, but its four tables had **0 valid rows of 2,000**: the sampler rejected
every generated row as missing `duration`, and smoke mode allows short tables, so those jobs reported
success; scoring then failed (`KeyError: 'duration'`) in the utility design matrix. A real run would
have ground every sampling job to its cap. Fixed centrally in `5d19f05`: `Card.columns`, `numeric` and
`categorical` leave dropped columns out, and `Card.source_columns` keeps the declared list for the two
places that read the raw source (`tests/test_drop_columns.py`). An earlier, narrower instance of the same
bug was fixed in `f49abd8` (data formatting). Re-mined with the fix, bank's rule sets are identical on every
seed (same rules, groups, kinds and targets); only the order of entries moved. 566 tests pass.

**The smoke passes** (jobs 43277-43285): all four tables 200 of 200 valid rows, scoring and Gate 2 ran
(its STOP verdict is a smoke's, on tiny models, and means nothing). `phase1-prereg-bank` is tagged on
this commit, and Bank's Phase 1 is launched on seeds 0, 1 and 2.

### 2.28 Adult's Phase 2 re-run with joint C through the pipeline (ACTUAL, EXPLORATORY; 2026-10-28)

The integration's GPU check (§2.24): `run_phase2.sh --exploratory`, jobs 43248-43264, everything through
the codebase. **Tuning** (`results/ar/adult/phase2/tuning.json`) selected the same point as the validated
grid, lr 3e-5 x 1 epoch at 12,000 pairs: training-side target wMAE 0.0733 / 0.0733 / **0.0534** / 0.0705 for
lr {1e-5, 3e-5} x epochs {1, 3}, against 0.0742 / 0.0754 / 0.0557 / 0.0694 in §2.22. **C trained and
scored on every seed** (`runs/adult/phase1/scores/C_model_s*`), with fresh samples:

| seed | target wMAE B / joint C / validated | held-out B / joint C / validated | utility A / B / joint C | parse |
|---|---|---|---|---|
| 0 | 0.1464 / **0.0657** / 0.0619 | 0.1205 / **0.0879** / 0.0848 | 0.7993 / 0.8285 / 0.8227 | 0.0185 |
| 1 | 0.1377 / **0.0853** / 0.0831 | 0.1762 / **0.0960** / 0.0896 | 0.8115 / 0.8289 / 0.8177 | 0.0263 |
| 2 | 0.0981 / **0.0765** / 0.0768 | 0.1405 / **0.1198** / 0.1143 | 0.7944 / 0.8206 / 0.8020 | 0.0180 |

The pipeline reproduces the validated result within sampling noise. Joint C's parse-failure rate is below
S55's 0.05 on every seed, against B's 0.0679 / 0.1454 / 0.0868.

**Confidence bands** (`results/ar/adult/confidence_bands.md`, §2.25), share of B's gap to the floor closed,
seeds 0 / 1 / 2: joint C on target rules below 0.8 **55% / 53% / 56%**, at or above 0.8 95% / 43% / -48%,
all 69% / 51% / 37%; on held-out rules 34% / 64% / 23% (< 0.8), 43% / 40% / 30% (>= 0.8). The original C
(`C_single_model`) stays near zero in every band (-10% to 7% on target); D3 closes ~100% of the target
gap in both bands. Joint C's gain is steadiest on the softer rules, where B does the most damage.

The go/no-go (job 43264) is still running; like Gate 2 it will stop on B's parse-failure precondition.

### 2.29 Gates are checks, not deciders (the user, 2026-10-28)

The user's standing instruction: every stage (A, B, C, D) runs on every dataset whatever Gate 1, Gate 2,
the lever check or the go/no-go says; each verdict is still computed exactly as before, with the same
thresholds, and is reported in one line beside the results. Done in code and in every document:

- `assoc/plan.py`: a Gate 1 count below S29 and, for Phase 2, any Gate 2 verdict other than GO are
  `GATE NOTE` warnings, no longer refusals (the card-status and S46 context refusals stay; they are not
  gates). `--exploratory` is kept for old command lines and has no effect.
- `assoc/gate2.py`, `assoc/gonogo.py`: a computed verdict exits 0, so a STOP no longer looks like a
  failed SLURM job; errors still exit 1.
- `assoc/lever_check.py`: an escalation prints a note and exits 0, so D1-D3, tuning and C still run
  (before, it killed the rest of the Phase-2 chain). `ESCALATE_EXIT` stays only to read old job records.
- `assoc/mine_rules.py`: a Gate 1 shortfall is "recorded as a note; the dataset still runs".
- `CLAUDE.md`, `protocol.md` §9, §10 and §13 G9, `roadmap.md` RUN, `RUNBOOK.md` §1-§2; tests updated to
  pin the new rule (the run goes ahead, the verdict is named in a note, the verdict on disk is never edited).

Unchanged: no threshold moves, no verdict is edited, and no result is presented as having passed a gate
it failed.

### 2.30 Bank Phase 1: DPO damages the rules here too (ACTUAL; 2026-10-28)

Jobs 43288-43314 (seed 0's B sample resubmitted once after the parser fix, `da9ff08`). Model setting,
seeds 0 / 1 / 2, from `runs/bank/phase1/scores/*/summary.json`:

| table | target wMAE | held-out wMAE | hardening | utility | parse failure |
|---|---|---|---|---|---|
| real data (floor) | 0.039 / 0.063 / 0.039 | 0.068 / 0.065 / 0.043 | 0 / 0 / 0 | 0.711 / 0.706 / 0.704 | - |
| A | 0.034 / 0.064 / 0.041 | 0.055 / 0.060 / 0.043 | 0 / 0 / 0 | 0.664 / 0.667 / 0.661 | 6.4% / 6.8% / 7.3% |
| B | **0.170 / 0.135 / 0.127** | **0.096 / 0.242 / 0.184** | **0.340 / 0.190 / 0.292** | 0.666 / 0.684 / 0.692 | 2.0% / 1.2% / 3.8% |

A sits at the real-data floor on every seed; B is 2-5x worse and hardens 19-34% of the target rules
(Adult: 9-24%). The Adult finding replicates on a second dataset. Gate 2 note: STOP: precondition
failed, because A's parse failure is above 0.05 (B's is not) -- noted, not blocking (§2.29). Phase 2
(pool, lever, D1-D3, tuning, joint C, scoring, go/no-go) launched straight after, jobs 43316-43332.

### 2.31 Bank Phase 2: joint C repairs half of B's damage on the target rules, none on held-out (ACTUAL; 2026-10-28)

Jobs 43316-43332, no failures, no resubmissions. Every C sample has `DONE` and 10,000 rows.
**Tuning** (`results/ar/bank/phase2/tuning.json`, seed 0, training side) selected lr 3e-5 x 1 epoch, as on
Adult: target wMAE 0.1240 / 0.1206 / **0.1045** / 0.1163 for lr {1e-5, 3e-5} x epochs {1, 3}; the last
point is excluded by the utility guard (0.7316 < B's 0.7666 - 0.01). Lever check: no escalation.

Model setting, seeds 0 / 1 / 2, from `runs/bank/phase1/scores/*_s*/score.json`:

| table | target wMAE | held-out wMAE | hardening | utility | parse failure |
|---|---|---|---|---|---|
| real data (floor) | 0.039 / 0.063 / 0.039 | 0.068 / 0.065 / 0.043 | 0 / 0 / 0 | 0.711 / 0.706 / 0.704 | - |
| A | 0.034 / 0.064 / 0.041 | 0.055 / 0.060 / 0.043 | 0 / 0 / 0 | 0.664 / 0.667 / 0.661 | 6.4% / 6.8% / 7.3% |
| B | 0.170 / 0.135 / 0.127 | 0.096 / 0.242 / 0.184 | 0.340 / 0.190 / 0.292 | 0.666 / 0.684 / 0.692 | 2.0% / 1.2% / 3.8% |
| **joint C** | **0.119 / 0.079 / 0.084** | 0.092 / 0.242 / 0.178 | **0.120 / 0.071 / 0.125** | 0.675 / 0.670 / 0.684 | **1.3% / 0.7% / 1.1%** |
| D1 | 0.169 / 0.128 / 0.124 | 0.101 / 0.243 / 0.196 | 0.300 / 0.214 / 0.229 | 0.661 / 0.682 / 0.684 | - |
| D2 (62 / 164 / 233 rows) | 0.115 / 0.125 / 0.081 | 0.159 / 0.257 / 0.212 | 0.422 / 0.486 / 0.213 | 0.581 / 0.624 / 0.669 | - |
| D3 | 0.049 / 0.068 / 0.039 | 0.096 / 0.236 / 0.173 | 0.060 / 0.048 / 0.021 | 0.672 / 0.672 / 0.689 | - |

Share of B's gap to the floor closed: joint C **39% / 78% / 49%** on target rules (mean 55%; Adult
69% / 51% / 37%), 13% / 0% / 4% on held-out (Adult 39% mean). D3 closes 93% / 94% / 100% of the target gap
and 0% / 3% / 8% of the held-out gap. Default setting: joint C 0.141 / 0.088 / 0.108 against B's
0.190 / 0.152 / 0.139.

Reading: on Bank the held-out failure is not joint C's: D3, which matches every target rule exactly,
leaves held-out error where B put it too. Fixing the target rules does not carry over to the other
rules on this dataset. Joint C keeps B's small utility change (both within 0.03 of A) and has the lowest
parse-failure rate of any model. D2 is unusable here (acceptance 0.2-0.8%, S44 short on every seed).

**Confidence bands** (`results/ar/bank/confidence_bands.md`), share of B's target gap closed by joint C:
46% / 86% / 62% below 0.8, 21% / 65% / 30% at or above 0.8; D3 91-103% in both. Held-out: joint C
64% / 1% / 6% (< 0.8) and 3% / -15% / -19% (>= 0.8). As on Adult, joint C helps most on the softer rules.

Go/no-go note (job 43332, `results/ar/bank/phase2/gonogo.json`, `docs/ar/bank/phase2.md`): STOP:
precondition failed, only because D2 is short (62 / 164 / 233 rows, S44 wants 10,000); B, C and D3 pass
the precondition (12 of 12 tables verified) -- noted, not blocking (§2.29). Gate 2: STOP on A's parse rate
(§2.30) -- noted, not blocking.

Next: a third dataset (Mushroom's DRAFT card has two open decisions, §2.26), or the write-up.

### 2.32 Results summary for Adult and Bank (2026-10-29)

`docs/ar/results.md` puts every metric for every seed in one place, under the protocol's names (wMAE,
exaggeration, hardening rate, exception retention, primary utility = mean AUROC, parse-failure rate,
exact-copy share, median DCR, forbidden-pair rate). Each table carries its share of B's gap to the floor
closed, the D2/D3 cost, the confidence bands and the gate notes. It is generated by the new
`python -m assoc.summary --datasets adult bank --preface docs/ar/results_preface.md --out docs/ar/results.md`,
which reads only finished `score.json` files and the committed result files. Nothing is re-scored, and
the test split is not read. The hand-written preface (`docs/ar/results_preface.md`) gives the short answer
and the caveats (D3 is closer on target rules; held-out transfer 39% on Adult but 6% on Bank; the
coin-flip control has been run on Adult only). Tests: `tests/test_summary.py`.

### 2.33 The professor's feedback, and the v2 arms built for it (2026-11-02)

**Feedback (2026-10-30):** (1) train on 6,000 original rows instead of 1,000 + 5,000 SMOTE; (2) use fewer rules (closed itemsets, top-K interesting rules); (3) say where the metrics come from.

**CPU checks behind the plan (real rows and B's existing pools only; the test split was not read; no model trained).** Scripts and outputs are in `results/ar/prof_feedback_2026-11-02/`.
- **SMOTE adds no new category combinations.** It copies every categorical value from a real row. 61-67% of the 6,000-row training frame is exact copies of real rows (`results/ar/{adult,bank}/phase1/floor_and_real/s*.json`, `privacy.reference.smote_augmented_exact_copy_share`).
- **6,000 rows halve the floor.** Target-rule floor wMAE, against the unused pool rows: Adult 0.032 / 0.035 / 0.040 → 0.016 / 0.016 / 0.017; Bank 0.036 / 0.057 / 0.038 → 0.018 / 0.021 / 0.020. Validated rules double: Adult 137-157 → 279-288 (`whatif_n_adult_bank.json`). At N = 1,000 the check reproduces the committed counts exactly.
- **Closed itemsets: not used.** Only 22-26 (Adult) and 10-38 (Bank) of 118-161 rules come from closed itemsets on the mining half. The other rules fail mostly because a near-universal value (capital-gain=0, native-country=United-States, default=no) happens to cover their small region in 500 rows (`closure_cause_adult_bank.txt`).
- **Top 20 by leverage.** Raking B's pool on these 20 instead of on all target rules raises the ESS fraction from 14/14/18% (Adult) and 4/18/15% (Bank) to 42/36/64% and 16/26/31%. It brings the training-side wMAE of all target rules from 0.127/0.129/0.087 and 0.153/0.131/0.104 down to 0.041/0.050/0.049 and 0.047/0.052/0.037. The top 20 by lift do far less (`rules_k_adult_bank.json`).
- **Caveat:** across the six existing C runs, ESS does not predict C's repair. Only 100-505 of 12,000 pairs hit the λ cap (`runs/<d>/phase2/s*/C/pair_stats.json`). So C_top20 is a test, not a predicted win.

**Built (user's go-ahead, 2026-11-02; branch `exp/ar-v2`; today's results tagged `results-v1-adult-bank`):**
- **Card field `split.n_aug`:** absent = vanilla's dynamic count, so every existing card is unchanged; 0 = no SMOTE. It reaches A's and B's command lines, the sampler's start frame, the scorer's SMOTE reference and the S42 length check, whose cache is keyed on it.
- **Card `adult_n6000`:** CONFIRMED, 6,000 rows, `n_aug: 0`. Its `test.csv` and `clean.csv` are byte-identical to adult's (sha256 `3c188512...` and `d8911d12...`).
- **Rules for `adult_n6000`:** ACTUAL rule mining, 279 / 279 / 288 validated, Gate 1 PASS 200 / 199 / 210 (`results/ar/adult_n6000/rules/`).
- **`pairs.top_k` / `top_k_rank` in the Phase-2 config:** `null` in `phase2.yaml`, so C is unchanged. `configs/ar/phase2_top20.yaml` differs only in `top_k: 20`, and a test pins that.
- **C variants `C_<name>`:** their own folder beside C (`--stage-name`), sampled and scored exactly as C, on every rule.
- **`run_phase2.sh` options:** `--c-variant NAME=CONFIG`, and `--c-selection PATH`, which skips the tuning grid and reuses `adult`'s selected point (lr 3e-5, 1 epoch, batch 16).
- **Tests:** `tests/test_v2_arms.py`.
- **Metric sources:** `research_spec.md` §9.1.
- **Smoke (SMOKE, seed 0, 2026-11-02):**
  - Phase 1: jobs 43884-43892. A's manifest records `--N_aug 0`, `n_aug_resolved 0` and 6,000 rows.
  - Phase 2: jobs 43894-43905, with C_top20 as 43910-43913. C_top20 raked 20 of the 151 target rules, C raked all 151; both were scored on every rule.
  - Every folder has DONE and a manifest; 12 score folders.
  - Two C_top20 attempts failed for my own path mistake: job 43898 (config in the login node's /tmp) and job 43906 (a `/home/...` spelling). `run_phase2.sh` now refuses such a path and hands the job the resolved `/u/...` path.

### 2.34 adult_n6000 and C_top20: results (ACTUAL, 2026-11-02)

Full write-up, with every metric and seed: `docs/ar/results_v2.md` (generated by `python -m assoc.summary --datasets adult adult_n6000 --preface docs/ar/results_v2_preface.md --out docs/ar/results_v2.md`). The numbers are means over seeds 0 / 1 / 2, model setting.

- **Floor and models (target wMAE):**
  - floor 0.020 (was 0.035 on adult);
  - A 0.049;
  - B 0.105, which hardens 22% of soft rules (adult: 16%);
  - C 0.077, closing 33% of B's gap (20 / 32 / 47%);
  - C_top20 0.069, closing 43% (45 / 45 / 38%);
  - D3 0.027, closing 92%.
- **DPO's damage persists with 6,000 real rows and no SMOTE.** B is 5× the floor (adult: 3.6×).
- **C_top20 against C:**
  - exaggeration +0.033 against +0.068 (B +0.041, floor +0.012);
  - exception retention 0.739 against 0.602 (B 0.622, floor 0.956);
  - held-out gap closed 24% against 27%;
  - utility 0.830 against 0.828 (B 0.840).
- **Raking on all target rules is extreme at this size.** On seeds 0 and 2 the ESS fraction is 0.116 and 0.081, 12 and 24 rules cannot be reached, and 2,093 and 1,178 of the 12,000 pairs are capped. C_top20 has at most 2 unreachable rules and 23 capped pairs. Seed 2 (most extreme weights) still gives C-all its best repair, so this explains the drop only in part.
- **D3 on held-out rules:** −9% mean; seed 2 is −106% (0.199 against B's 0.108).
- **Parse failures:** every one of the 36 sampled tables is below 5% (largest 4.33%, A model s2). B's mean is 2.0% (adult: 10.0%).
- **Privacy:** A's median DCR 0.186 equals the hold-out's 0.182-0.187; B 0.085, C 0.091, C_top20 0.093.
- **Gate notes (not deciders):**
  - Gate 2 GO, conditions (a) and (b) in every seed: the first GO in the project.
  - Lever check escalate: seed 0 mix share 0.541 against 0.50.
  - Go/no-go STOP, precondition failed: D2 has 103 / 385 / 125 rows, and the lever check escalated.
- **Run incidents, all fixed and committed:**
  - Jobs 43943/43944: all six C trainings stopped in 32 s, because the relative `--selection` path was read as "not tuned".
  - Job 43980: a 30-digit generated number crashed the table build; the parser now rejects |x| >= 2**63. No earlier table holds |x| >= 1e15.
  - Neither produced a wrong number.

### 2.35 bank_n6000 and C_top20: results (ACTUAL, 2026-11-03)

Write-up: `docs/ar/results_v2.md` (all four datasets; preface `docs/ar/results_v2_preface.md`). The numbers are means over seeds 0 / 1 / 2, model setting.

- **Floor and models (target wMAE):**
  - floor 0.022 (bank: 0.047);
  - A 0.033;
  - B 0.160, which is 7.3× the floor (bank: 3.1×), hardens 49% of soft rules (bank: 27%) and keeps 6.5% of the real exceptions (bank: 23.6%);
  - C 0.139, closing 16% of B's gap (12 / 15 / 20%);
  - C_top20 0.126, closing 26% (19 / 26 / 32%);
  - D3 0.039, closing 88%, with 80 / 48 / 58% duplicate rows.
- **Held-out gap closed:** C −7%, C_top20 +1%, D3 9%.
- **Utility:** about 0.67 for A, B, C and C_top20.
- **Raking on B's pool is extreme:**
  - all target rules: ESS 0.9 / 2.8 / 3.7%, 13-58 rules unreachable, 2,406-7,493 of 12,000 pairs capped;
  - the top 20: ESS 4.4 / 5.8 / 15.7%.
- **Gate notes:**
  - Gate 2 STOP, precondition: A's model-setting parse failure is 7.0 / 7.1 / 7.3%.
  - Lever check: no escalation.
  - Go/no-go STOP, precondition: D2 has 46 / 39 / 109 rows.
  - None stopped a stage.
- **Run:** no incident. 36 score folders, all with DONE and a manifest.

### 2.36 C_top20 on the original setting, 1,000 rows + SMOTE (ACTUAL, 2026-11-05)

The user's go (E1): C_top20 (`configs/ar/phase2_top20.yaml`, rake on the 20 target rules with the
largest leverage, supp(A ∪ b) − supp(A)·supp(b) on the training rows) on `adult` and `bank`, reusing
each dataset's B pools and its own tuned point (`results/ar/<d>/phase2/tuning_selection.json`, lr 3e-5,
1 epoch). Only the variant's jobs were submitted (44342-44364), so no committed v1 result was rewritten.
All 12 tables have DONE, a manifest and 10,000 rows; all 12 score runs have DONE and a manifest; no
traceback. Share of B's gap closed, model setting, seeds 0 / 1 / 2 (`runs/<d>/phase1/scores/C_top20_model_s*`):

| | C, all target rules | C_top20 |
|---|---|---|
| adult, target | 69 / 51 / 37% (52%) | 77 / 33 / 40% (50%) |
| adult, held-out | 36 / 59 / 23% (39%) | 50 / 50 / 24% (41%) |
| bank, target | 39 / 78 / 49% (55%) | 36 / 54 / 41% (44%) |
| bank, held-out | 13 / 0 / 4% (6%) | −5 / −7 / 10% (−1%) |

Utility unchanged (C_top20 AUROC 0.809-0.822 adult, 0.678-0.687 bank); parse failure 0.7-3.0%.
Reading: fewer rules are not better on their own. At 1,000 + SMOTE plain C ties (adult) or wins (bank);
C_top20 wins only at 6,000 real rows (§2.34-2.35), where raking on every target rule is extreme.
Plain C stays the main method. Next-meeting deck (claude.ai artifact) updated with these numbers.

### 2.37 Greedy rule selection, C_greedy20, in all four settings (ACTUAL, 2026-11-05)

`pairs.top_k_rank: greedy` (`assoc.calibrate.greedy_rules`, `configs/ar/phase2_greedy20.yaml`, commit
`514dc99`): each step adds the target rule furthest from its training-row target under the current raking
weights on B's pool, weighted by its training-row region share, then re-rakes. Training rows and B's
pool only. CPU trial first (training side, all target rules after raking): greedy's 20 rules left the
lowest error of every 20-rule choice in all 12 seed-settings, with more concentrated weights than leverage.
GPU trial: jobs 44373-44412; 24 tables (DONE, manifest, 10,000 rows) and 24 score runs, no traceback.
Share of B's gap closed, model setting, mean of seeds 0 / 1 / 2 (per seed in parentheses):

| setting | C, all rules | C_top20, leverage | C_greedy20 |
|---|---|---|---|
| adult, target | 52% (69/51/37) | 50% (77/33/40) | **59%** (72/45/60) |
| bank, target | **55%** (39/78/49) | 44% (36/54/41) | 52% (40/80/37) |
| adult_n6000, target | 33% (20/32/47) | 43% (45/45/38) | **53%** (50/63/46) |
| bank_n6000, target | 16% (12/15/20) | **26%** (19/26/32) | 25% (27/25/22) |
| adult, held-out | 39% | 41% | **44%** |
| bank, held-out | **6%** | −1% | −1% |
| adult_n6000, held-out | 27% | 24% | **30%** |
| bank_n6000, held-out | −7% | 1% | **10%** |

Greedy beats leverage on target rules in three settings and ties it on bank_n6000; it beats all rules in
three, and trails it on bank at 1,000 + SMOTE (52% against 55%, inside the seed spread). Mean over the
four settings: all rules 39%, leverage 41%, greedy 47%. Exaggeration is the lowest or within 0.006 of it
in every setting; utility unchanged (0.820 / 0.679 / 0.834 / 0.673); parse failure unchanged.

### 2.38 hotel: Phase 1 results (ACTUAL, 2026-11-06); Phase 2 queued

Card `configs/ar/datasets/hotel.yaml` CONFIRMED (commit `a296fd7`, `datasets.md` §2.7), original setting
(1,000 rows + SMOTE). Phase 1 jobs 44447-44465, all 23 tasks COMPLETED; every stage folder has DONE and
`manifest.json`. Target-rule wMAE per seed 0 / 1 / 2 (`results/ar/hotel/gate2.json`): floor 0.026 / 0.038
/ 0.025, A 0.027 / 0.038 / 0.034, B 0.122 / 0.188 / 0.091 (3.7-5.0x the floor; Adult 2.5-5.0x, Bank
2.1-4.3x). B hardens 0.47 / 0.29 / 0.31 of the target rules (Adult 0.09-0.24), A none. Gate 2: STOP
(parse failure 7-11% > 5% on A and B; B's utility 0.756 vs A's 0.776) -- noted, not blocking.
The background watcher meant to chain Phase 2 ended with the previous session, so Phase 2 was submitted
by hand on 2026-11-06: C and C_greedy20, adult's selected point (`--c-selection
results/ar/adult/phase2/tuning_selection.json`), jobs 44515-44538, all 30 tasks COMPLETED; the 12 C
score runs have DONE, `manifest.json` and 10,000 rows; logs carry only the usual conda entry-point warning.

Phase 2 results (ACTUAL), model setting, share of B's gap closed, mean (seeds 0 / 1 / 2), from
`runs/hotel/phase1/scores/*/summary.json`:

| | target rules | held-out | exaggeration (target) | exception retention | utility | parse failure |
|---|---|---|---|---|---|---|
| B | 0% | 0% | +0.053 | 0.30 | 0.756 | 0.077 |
| C, all rules | 29% (11 / 35 / 41) | −6% | +0.052 | 0.39 | 0.755 | 0.019 |
| C_greedy20 | **46%** (37 / 54 / 46) | 7% | +0.030 | 0.51 | 0.748 | 0.016 |

Lower than adult (C 52%, C_greedy20 59%) and bank (55%, 52%) in the same setting (§2.37). The 20 rules
beat all rules on every seed, as on adult. Go/no-go: STOP on preconditions (B parse failure on seeds 0
and 2, D2 30 / 52 / 118 rows) -- noted, not blocking (`results/ar/hotel/phase2/gonogo.json`,
`docs/ar/hotel/phase2.md`).

### 2.39 Two more study datasets prepared: acs_income and census_kdd (2026-11-06)

Both cards CONFIRMED and committed (`d20eea8`, `62d6771`; `datasets.md` §2.8, §2.9), each source file
converted once by a recorded script in `configs/ar/datasets/sources/`. `prepare_data` counts match the
cards exactly; `mine_rules` results (`results/ar/<d>/rules/`):

| dataset | rows (clean) | columns | target rules | held-out | Gate 1 | rules with a "not applicable" code | training confidence >= 0.9 |
|---|---|---|---|---|---|---|---|
| acs_income | 1,664,500 | 9 | 34 / 20 / 21 | 10 / 20 / 14 | PASS 37 / 36 / 31 | 0% | 11 / 2 / 20% |
| census_kdd | 215,574 | 14 | 163 / 167 / 288 | 217 / 173 / 91 | PASS 397 / 373 / 382 | 22 / 17 / 17% | 23 / 26 / 24% |
| (adult) | 45,222 | 15 | | | | 0 / 2 / 0% | 20 / 19 / 21% |
| (bank) | 45,211 | 16 | | | | 24 / 21 / 24% | 25 / 16 / 15% |
| (hotel) | 119,386 | 20 | | | | 17 / 16 / 12% | 22 / 21 / 19% |

The "not applicable" and confidence shares are over target plus held-out rules (a CPU pre-check, not a
gate). Not yet run on the GPU: Phase 1 needs about 8.5 GB per dataset and the disk has about 8 GB free
while hotel's Phase 2 runs (see §7, 2026-11-06).

### 2.40 acs_income: Phase 1 and Phase 2 results (ACTUAL, 2026-11-06)

Original setting (1,000 rows + SMOTE). Phase 1 jobs 44547-44565 (23 tasks COMPLETED); Gate 2 **GO**
(conditions a, b, c on every seed). Phase 2 chained by the watcher: jobs 44573-44598, all 30 tasks
COMPLETED; the 12 C score runs have DONE, `manifest.json` and 10,000 rows; no traceback in any log.
C and C_greedy20 reuse adult's selected point. Model setting, share of B's gap closed, mean (seeds
0 / 1 / 2), from `runs/acs_income/phase1/scores/*/summary.json`:

| | target rules | held-out | exaggeration (target) | hardening | exception retention | utility | parse failure |
|---|---|---|---|---|---|---|---|
| A | 79% | 77% | +0.041 | 0.00 | 0.80 | 0.764 | 0.020 |
| B | 0% | 0% | +0.099 | 0.12 | 0.35 | 0.759 | 0.008 |
| C, all rules | 71% (50 / 76 / 89) | 21% | +0.036 | 0.00 | 0.69 | 0.763 | 0.005 |
| C_greedy20 | **74%** (56 / 74 / 92) | 19% | +0.039 | 0.02 | 0.77 | 0.763 | 0.005 |

The highest share of any dataset (adult 52% / 59%, bank 55% / 52%, hotel 29% / 46%). ACS has only
34 / 20 / 21 target rules, so on seeds 1 and 2 the 20 rules are nearly all of them. Go/no-go: STOP on
preconditions (D2 508 / 1,191 / 1,878 rows) -- noted, not blocking (`results/ar/acs_income/phase2/gonogo.json`).

### 2.41 census_kdd: Phase 1 and Phase 2 results (ACTUAL, 2026-11-07)

Original setting (1,000 rows + SMOTE). Phase 1 jobs 44635-44653, 23 tasks COMPLETED; the 12 A/B sample
folders have 10,000 rows and all 36 score folders have DONE and `manifest.json`; no traceback. Gate 2
**GO** (conditions a and c on every seed). Phase 2 chained by the watcher: jobs 44682-44705, all 30
tasks COMPLETED; the 6 C trainings and 12 C sample and score runs have DONE and `manifest.json`, and every
sample has 10,000 rows; no traceback in any log (only the harmless conda-libmamba line). C and
C_greedy20 reuse adult's selected point. Target rules 163 / 167 / 288, held-out 217 / 173 / 91.
Model setting, from `runs/census_kdd/phase1/scores/*/summary.json`:

| | target wMAE (s0 / s1 / s2) | share closed, target | held-out | exaggeration (target) | hardening | exception retention | utility | parse failure |
|---|---|---|---|---|---|---|---|---|
| floor (real rows) | 0.036 / 0.037 / 0.032 | | | | | | | |
| A | 0.039 / 0.056 / 0.051 | 80% | 88% | +0.036 | 0.00 | 0.79 | 0.760 | 0.049 |
| B | 0.129 / 0.111 / 0.094 | 0% | 0% | +0.071 | 0.24 | 0.32 | 0.764 | 0.015 |
| C, all rules | 0.082 / 0.080 / 0.081 | 38% (51 / 42 / 20) | 24% | +0.066 | 0.13 | 0.49 | 0.768 | 0.006 |
| C_greedy20 | 0.070 / 0.071 / 0.058 | **59%** (63 / 54 / 58) | 21% | +0.047 | 0.13 | 0.55 | 0.773 | 0.007 |

B's target wMAE is 3.0-3.6x the floor (A 1.1-1.6x); B hardens 0.24 of the target rules (A none) and keeps
0.32 of the exceptions (A 0.79). Unlike acs_income, census has 160-290 target rules, so the 20 rules are
a real subset, and they still close more than all rules do. Lever check: no escalation
(`results/ar/census_kdd/phase2/lever_check.json`). Go/no-go: STOP on preconditions (D2 174 / 180 / 168
rows) -- noted, not blocking (`results/ar/census_kdd/phase2/gonogo.json`).

### 2.42 mushroom: Phase 1 and Phase 2 results (ACTUAL, 2026-11-07)

Original setting (1,000 rows + SMOTE). Phase 1 jobs 44659-44677 and Phase 2 jobs 44713-44738, all tasks
COMPLETED; the 12 A/B and 12 C sample folders have 10,000 rows, all 36 score folders and the 6 C trainings
have DONE and `manifest.json`; no traceback. Target rules 952 / 861 / 988, held-out 748 / 816 / 729.
Model setting, from `runs/mushroom/phase1/scores/*/summary.json`:

| | target wMAE (s0 / s1 / s2) | share closed, target | held-out | exaggeration (target) | hardening | exception retention | utility | parse failure |
|---|---|---|---|---|---|---|---|---|
| floor (real rows) | 0.032 / 0.038 / 0.031 | | | | | | | |
| A | 0.046 / 0.053 / 0.049 | 90% | 88% | +0.019 | 0.00 | 0.89 | 0.982 | 0.054 |
| B | 0.254 / 0.235 / 0.150 | 0% | 0% | -0.052 | 0.25 | 0.57 | 0.975 | 0.047 |
| C, all rules | 0.254 / 0.290 / 0.127 | -3% (0 / -28 / 19) | -20% | -0.068 | 0.12 | 0.85 | 0.975 | 0.022 |
| C_greedy20 | 0.258 / 0.198 / 0.190 | -6% (-2 / 18 / -33) | -18% | -0.083 | 0.12 | 1.08 | 0.972 | 0.021 |

B's damage is the largest of the six datasets (4.8-7.9x the floor), but it is of a different kind: B
weakens the rules on average (exaggeration -0.052) where on the other datasets it strengthens them. C
does not undo it on either rule set. Gate 2: STOP (A and B parse failure 0.051-0.097 above 0.05) --
noted, not blocking. Go/no-go: STOP on preconditions (B seed 0 parse 0.097; D2 27 / 21 / 25 rows).

### 2.43 Phase 1 for the five new runs (ACTUAL, 2026-11-08); Phase 2 queued

hotel_n6000, acs_income_n6000, census_kdd_n6000 (jobs 44753-44809), credit_default and
credit_default_n6000 (44810-44847): 23 tasks each, all COMPLETED. Each run has A and B DONE on 3
seeds, 12 sample folders with 10,000 rows, 15 score folders with DONE and `manifest.json`, and no
traceback. The watchers died with the session before chaining Phase 2, which was submitted by hand
on 2026-11-08 (last jobs 44955, 44979, 45003, 45027, 45051). B's damage on target rules, model
setting, from `runs/<d>/phase1/scores/*/score.json`, mean of 3 seeds:

| dataset | 1,000 + SMOTE: floor / B wMAE | B / floor | 6,000 real: floor / B wMAE | B / floor | B hardening (1k / 6k) | B exception retention (1k / 6k) |
|---|---|---|---|---|---|---|
| adult | 0.035 / 0.127 | 2.5-5.0x | 0.020 / 0.105 | 3.9-6.1x | 0.16 / 0.22 | 0.51 / 0.62 |
| bank | 0.047 / 0.144 | 2.1-4.3x | 0.022 / 0.160 | 6.0-10.0x | 0.27 / 0.49 | 0.24 / 0.06 |
| hotel | 0.030 / 0.134 | 3.7-5.0x | 0.014 / 0.133 | 8.2-12.2x | 0.36 / 0.37 | 0.30 / 0.33 |
| acs_income | 0.033 / 0.117 | 2.2-5.0x | 0.017 / 0.136 | 7.2-9.9x | 0.12 / 0.18 | 0.35 / 0.40 |
| census_kdd | 0.035 / 0.111 | 2.9-3.6x | 0.015 / 0.107 | 6.4-7.9x | 0.24 / 0.24 | 0.32 / 0.52 |
| credit_default | 0.035 / 0.115 | 2.4-4.1x | 0.021 / 0.151 | 5.9-8.5x | 0.13 / 0.16 | 0.38 / 0.27 |

With 6,000 real rows the floor halves, but B's error stays at 0.105-0.160: more real data does not
reduce the damage, so the ratio grows. Gate 2 (notes, not blocking): GO for acs_income_n6000; STOP on
preconditions for hotel_n6000, census_kdd_n6000, credit_default, credit_default_n6000 (A's parse
failure 0.051-0.127 above 0.05 on some seeds; credit_default also B's utility 0.669 against A's 0.702)
(`results/ar/<d>/gate2.json`).

### 2.44 Phase 2 for the five new runs: all twelve settings complete (ACTUAL, 2026-11-09)

Jobs 44932-45051 (hotel_n6000, acs_income_n6000, census_kdd_n6000, credit_default, credit_default_n6000),
30 tasks per run, all COMPLETED by 2026-11-09 02:09. Each run has the 6 C trainings (C and C_greedy20,
3 seeds) with DONE and `manifest.json`, 12 C sample folders with 10,000 rows, 12 C score folders with
DONE and `manifest.json`, and no traceback in any Phase 2 log. Target / held-out rules per seed:
hotel_n6000 357/392, 399/382, 528/258; acs_income_n6000 86/18, 59/43, 92/21; census_kdd_n6000 241/501,
476/261, 471/219; credit_default 471/189, 294/494, 455/227; credit_default_n6000 514/276, 473/349, 375/377.

All twelve settings, model setting, share of B's gap closed = (B − X) / (B − floor) per seed, mean of 3
seeds (per seed in brackets), from `runs/<d>/phase1/scores/*/summary.json`:

| dataset | rows | target floor / B wMAE | C, all rules: target | C, 20 rules: target | held-out: all / 20 | utility B / C / C 20 |
|---|---|---|---|---|---|---|
| adult | 1,000 + SMOTE | 0.035 / 0.127 | 52% (69 / 51 / 37) | 59% (72 / 45 / 60) | 39% / 44% | 0.826 / 0.814 / 0.820 |
| adult | 6,000 | 0.020 / 0.105 | 33% (20 / 32 / 47) | 53% (50 / 63 / 46) | 27% / 30% | 0.840 / 0.828 / 0.834 |
| bank | 1,000 + SMOTE | 0.047 / 0.144 | 55% (39 / 78 / 49) | 52% (40 / 80 / 37) | 6% / −1% | 0.681 / 0.676 / 0.679 |
| bank | 6,000 | 0.022 / 0.160 | 16% (12 / 15 / 20) | 25% (27 / 25 / 22) | −7% / 10% | 0.668 / 0.670 / 0.673 |
| hotel | 1,000 + SMOTE | 0.030 / 0.134 | 29% (11 / 35 / 41) | 46% (37 / 54 / 46) | −6% / 7% | 0.756 / 0.755 / 0.748 |
| hotel | 6,000 | 0.014 / 0.133 | 4% (12 / −18 / 17) | 34% (22 / 35 / 45) | −6% / 4% | 0.779 / 0.775 / 0.792 |
| acs_income | 1,000 + SMOTE | 0.033 / 0.117 | 71% (50 / 76 / 89) | 74% (56 / 74 / 92) | 21% / 19% | 0.759 / 0.763 / 0.763 |
| acs_income | 6,000 | 0.017 / 0.136 | 62% (66 / 40 / 79) | 60% (61 / 41 / 78) | 0% / 10% | 0.775 / 0.775 / 0.774 |
| census_kdd | 1,000 + SMOTE | 0.035 / 0.111 | 38% (51 / 42 / 20) | 59% (63 / 54 / 58) | 24% / 21% | 0.764 / 0.768 / 0.773 |
| census_kdd | 6,000 | 0.015 / 0.107 | 16% (6 / 25 / 18) | 41% (36 / 41 / 45) | 8% / 23% | 0.790 / 0.778 / 0.790 |
| credit_default | 1,000 + SMOTE | 0.035 / 0.115 | **−25%** (−48 / −3 / −24) | 49% (54 / 49 / 45) | −9% / 44% | 0.669 / 0.666 / 0.666 |
| credit_default | 6,000 | 0.021 / 0.151 | **−8%** (−13 / −10 / −2) | 42% (33 / 43 / 51) | −17% / 30% | 0.700 / 0.698 / 0.702 |

What the table shows:
- "C, 20 rules" closes 25-74% of B's gap on the target rules, and is above zero on every seed of every
  setting (22-92%). It beats C with all rules in 10 of 12 settings (not bank 1,000 + SMOTE, 52 vs 55, or
  acs_income 6,000, 60 vs 62). On held-out rules it is at or above zero in 11 of 12 (bank 1,000 + SMOTE −1%).
- With 6,000 real rows both C variants close less of the gap than with 1,000 + SMOTE on every dataset
  except credit_default's C with all rules (−25% to −8%, still below zero). B's damage itself does not
  shrink with more data (§2.43).
- credit_default is the first dataset where C with all rules makes the target rules worse than B on every
  seed of both settings, while "C, 20 rules" closes 42-49% and also helps the held-out rules (44%, 30%).
  B's damage on credit_default is ordinary (§2.43), unlike mushroom (§2.42). Not yet diagnosed.
- Utility (AUROC) of B, C and "C, 20 rules" stays within 0.017 of each other in every setting.

Lever check: no escalation on any of the five (`results/ar/<d>/phase2/lever_check.json`). Go/no-go: STOP on
preconditions for all five, because D2 keeps only 26-485 of 10,000 rows (`results/ar/<d>/phase2/gonogo.json`)
-- noted, not blocking.

## 3. Failed or abandoned approaches, and corrected mistakes

- **FDs via DPO (abandoned).** Preserving functional dependencies with DPO was unreliable. Diagnosis (reasoning and literature, not new experiments):
  - an FD is a multi-row property, while DPO pairs act on one row;
  - errors compound across repeated LHS values;
  - GReaT is any-order, so the conditional DPO edits may not be the one used at sampling;
  - small samples produce spurious FDs;
  - easy random negatives carry little signal.

  The FD branch (`exp/fd`) is out of scope. Do not use or compare with it.
- **Frequency-matched 90/10 pairs (rejected; TOY).** They overshoot to 0.95–1.00, because DPO counts the reference model's knowledge twice and multiplies it by 1/β.
- **Hard filtering as calibration (rejected; STAND-IN).** It does not help soft rules (0.079 → 0.081).
- **Mistakes found and fixed before the handoff:**
  1. Numeric item labels like `age<26` broke column parsing, which produced same-column "forbidden pairs". All items now use `col=…`.
  2. Binning `education-num` produced fake soft rules (for example {education-num=[10,13)} → education=Some-college at 0.776). It is now excluded.
  3. Soft rules were once described as "confidence 0.5–0.98". In fact the 0.5 floor applies only on the mining half; soft means pooled confidence < 0.98.
  4. The Married → Male target is 0.867 (1,000 training rows), not 0.888 (the test value).
  5. Held-out rules are not unseen data.
  6. Gate 2 condition (b) ignores the floor's own positive exaggeration. Found at handoff, and open as Q2.

## 4. Repository and environment facts

### 4.1 Data on disk
- `datasets/adult/data/adult.zip` is the raw UCI archive (sha256 in `protocol.md` S02). It is the source for this experiment.
- `datasets/adult/data/adult.csv` and `adult_2k.csv` are **not used**:
  - their preparation script is not on this branch;
  - they drop `fnlwgt`, `capital-gain` and `capital-loss`;
  - their stratified split has an unknown seed.
- The other datasets on disk (BRFSS, business_licenses, diabetes_UCI, university, wilt) are in scope through dataset cards, one at a time after Adult. Their facts, proposed values and open decisions are in `datasets.md`.
  - Their `data/` files were made by preparation scripts that are not on this branch. The cards use the `source/` files where they exist and re-split with the generic rule.
  - Everything under `datasets/` is git-ignored. Only `csv/example/wilt.csv` is tracked.

### 4.2 Environment

**`retabsyn_ar` (S80, built 2026-10-11, roadmap B1).** `conda create --clone retabsyn` (50,518 files, 6,986 MB; the clone took about 80 minutes over NFS), then `pip install -c env/constraints_before.txt statsmodels pytest` and `mlxtend`.
- Added: `mlxtend 0.23.4`, `statsmodels 0.15.0` (the sandbox version), `pytest 9.1.1`, and the transitive `formulaic 1.2.2`, `patsy 1.0.3`, `interface_meta 2.0.1`, `wrapt 2.5.0`, `pluggy 1.6.0`, `iniconfig 2.3.1`, `tomli 2.5.0`. Ten additions, nothing removed or changed (`env/freeze_diff.txt`); lock sha256 `a5a42cb62820e3cb…`.
- The constraints file pins all 99 packages that were already installed, so the three additions could not move the core stack. Verified unchanged: torch 2.6.0+cu118, transformers 4.48.0, trl 0.13.0, be-great 0.0.9, datasets 5.0.1, numpy 2.2.6, pandas 2.3.3, scikit-learn 1.7.2, scipy 1.15.3. `pip check`: "No broken requirements found".
- `mlxtend 0.23.4` (Q12, settled 2026-10-12). Neither `0.25.0` (needs Python >= 3.11) nor `0.24.0` (needs scipy >= 1.16.3, which has no Python 3.10 build) can be installed here; 0.23.4 is the newest that resolves against the pinned stack, and it moved nothing (`pip check` clean). Its equivalence is **measured, not assumed**: see §2.6.
- Files: `env/freeze_before.txt`, `env/constraints_before.txt`, `env/requirements.lock.txt` (sha256 recorded in every manifest), `env/freeze_diff.txt`.

**Original `retabsyn` env (untouched; the vanilla baseline):**
- Python 3.10.21, torch 2.6.0+cu118, transformers 4.48.0.
- trl 0.13.0 and be-great 0.0.9 are the unmodified wheels.
- Other versions: datasets 5.0.1, numpy 2.2.6, pandas 2.3.3, scikit-learn 1.7.2, xgboost 3.2.0, catboost 1.2.10, dython 0.7.12.
- Missing: peft, sdmetrics, mlxtend, statsmodels, pytest.

**Environment files:**
- `environment.yml` is an aarch64 lock and cannot be created on these nodes.
- `environment.x86_64.yml` pins torch 2.4 (CUDA 12.1), transformers >= 4.46 and < 4.48, datasets 3.2.0, numpy 1.26, trl 0.13.0 and be-great 0.0.9. It is the S80 fallback.

**Hugging Face cache:**
- `gpt2` is cached under `~/.cache/huggingface`; `distilgpt2` is not.
- No HF token is saved.
- Whether compute nodes have internet access is unknown.

### 4.3 Vanilla quirks that B keeps (do not fix)
From audit §8.2, numbered as there:
- **#1** Prompt and completion are joined with no ", ".
- **#2** A Type II perturbation is lost when the perturbed column is the leftmost one involved.
- **#3** The correlation matrix is built continuous-then-categorical but indexed by table position.
- **#4** `--shuffle 1` does not change the strings.
- **#5** `--split_ratio` is the probability of a second pair, so every Type II pair perturbs two column pairs.
- **#6** Pairs come from real + SMOTE rows.
- **#7** EOS is appended to completions, and Type I/II completions always end at the last column.
- **#8** The Type I chosen value is raw, while the rejected value is reformatted.
- **#9** The result of `load_from_dir` is discarded.
- **#10** `--dpo_data` defaults to 2, which crashes; pass 0.
- **#11** Some arguments are unused (`--max_seq_len`, `--syn_to_train_ratio`, `--model_type`).
- **#13** `import smote` has side effects.
- **#15** `max_seq_len` is computed from row 0.
- **#16** `--minor_to_major_ratio` drift. That flag is not used here.

Seeding the pair split with `--pair_split_seed` is allowed: it adds no new behaviour, only determinism. Quirks #12 and #14 are handled outside the vanilla code (§4.4).

**The one deviation from vanilla's behaviour: the degenerate-perturbation guard
(`--allow_degenerate_perturbation`, protocol §5.2; decided by the user on 2026-10-13, Q14 option
(a)).** `create_perturbed_dataset`'s correlation branch draws a replacement value with
`np.random.choice`, and raises `ValueError: 'a' cannot be empty unless no samples are taken` when
there is nothing to draw from: a **constant** categorical column (no other value) or a numeric
column whose `pd.qcut(col, Q=10, duplicates='drop')` edges **collapse to one bin** (no other bin).
Vanilla guards both cases in its target-only branch and neither in the correlation branch.

- **Why it is a deviation and not a quirk to keep.** Without it there is no B at all: the function
  raises before the first optimiser step, on **every Adult seed** (first failing row 4 / 17 / 0 for
  seeds 0 / 1 / 2), so the quirk-preserving option is "no experiment".
- **Why vanilla never met it.** The authors' own prepared `datasets/adult/data/adult.csv` keeps 12
  of the 15 UCI columns: `fnlwgt`, `capital-gain` and `capital-loss` are absent
  (`markdowns/main_repo_audit.md:359`). Those are exactly the point-mass columns. S01 keeps all 15.
- **What the guard does.** It leaves that column unperturbed for that pair and takes **no** random
  draw, which is what the target-only branch does. No other path changes.
- **It changes no threshold and no setting**, and no data: the rule sets, the frozen bins, the
  forbidden pairs, the floors and the §4.8 regression are untouched, so the `phase1-prereg-adult`
  tag stands as it is and is **not** moved or recreated. The deviation is dated after the tag,
  which is how it should read.
- **How often it fires**, at the arguments the §5.3 command really uses (`--split_ratio` defaults
  to 1, which vanilla reads as "probability of a second perturbed pair", quirk #5, so every row
  perturbs two pairs): **816 / 379 / 805** firings for seeds 0 / 1 / 2, all in the numeric branch,
  only on `capital-gain` (420 / 0 / 414) and `capital-loss` (396 / 379 / 391); 0 in the categorical
  branch, because Adult has no constant column. Of the 6,000 rows, 755 / 364 / 761 contain at least
  one firing. Recorded in every B manifest under `checks.perturbation`; the seed-0 numbers here are
  the ones the real B run printed in its own log (job 41429), which is why the CPU measurement and
  the GPU run agree exactly.
- **Pairs where `chosen == rejected`**, counted apart by cause: **397 / 203 / 389** of the 6,000
  pairs per seed, of which 330 / 139 / 326 follow a guard firing and **67 / 64 / 63 are vanilla
  quirk #2** (the perturbed column lands in the prompt). Unguarded vanilla raises after 12 / 10 / 0
  rows, so it never produces those pairs at all.
- **A caution for the report.** Earlier counts in this file's history (450 / 200 / 432, then
  429 / 206 / 451) were measured with the *function's* default `p = 0.1`, one perturbed pair per
  row, not the `p = 1` the command passes. Any claim about pair counts must say which `p` it used.
- **Proofs** (`tests/test_degenerate_guard.py`, 11 tests): full-run byte identity on a frame where
  the guard cannot fire; identity with vanilla's own partial output up to the row where vanilla
  raises; the firing counts and columns above; and the static diff limited to the §5.2 list
  (`tests/test_vanilla_flags.py`).
- **Why the numbers moved twice, and what did not move.** The 2026-10-12 diagnostic returned a
  substitute bin and then let vanilla take the `np.random.uniform` draw after the failing line,
  which the guard does not; and both early measurements used `p = 0.1` instead of the command's
  `p = 1`. Either difference shifts the shared random stream from the first firing on, so the
  per-seed totals differ. What is invariant in every measurement: the guard fires **only** in the
  numeric branch and **only** on `capital-gain` and `capital-loss`, and every numeric draw on those
  two columns fires, because one bin can never offer a different bin.

### 4.4 Operational hazards and how the protocol handles them

| Hazard | Handling |
|---|---|
| Unlimited DPO checkpoints, about 1.5 GB each | `--save_strategy no` (S36) |
| be_great writes `trainer_great/` in the working directory | Jobs run with their own run folder as the working directory |
| Fixed output names in the vanilla run scripts | Do not use `runPretrain.sh` or `runFinetuneFeatureTarget.sh`. Use `slurm/ar/` with per-run folders |
| Re-running `pretrain.py` on an existing checkpoint folder samples from an untrained GPT-2 (#14) | `DONE` discipline, and unfinished folders are deleted before a retry |
| Unseeded pair split and sampling (#12) | `--pair_split_seed`, and a seeded sampler |
| Sampling drops rows silently | `assoc/sample.py` counts every failure |
| Only one GPU node; no partition time limit | `--time` set from the timing run |
| No scratch space; 200 GB NFS home | Keep `runs/` small |
| Vanilla scripts hard-code `HOME` and conda paths | New scripts take paths only from `slurm/ar/common.sh` |
| On `dgx-v100-01` `$HOME` is `/home/student/2023/es23btech11010`, which carries **no** `.cache`; the Hugging Face cache and the conda envs are reachable only as `/u/student/2023/es23btech11010` (measured in job 41142, 2026-10-11). Both spellings work on the login node, so this only shows up inside a job | `slurm/ar/common.sh` resolves `AR_ENV_PREFIX` and `HF_HOME` from derived candidates (`$HOME`, then the repository's parent) and activates conda **by prefix**, because the compute node does not resolve the environment by name either |
| SLURM copies a batch script into its spool directory, so `${BASH_SOURCE[0]}` does not point at the repository (job 41139) | `slurm/ar/*.sbatch` locate `common.sh` through `${AR_REPO:-${SLURM_SUBMIT_DIR:-$PWD}}` and fail with a clear message if it is unreadable |
| The site's `sbatch` wrapper rejects `--wrap` ("Script arguments not permitted with --wrap option") | Use a script file; pass parameters as positional arguments |
| Stale `__pycache__/` in the working tree (`scripts/__pycache__`, `tests/__pycache__`; no `.pytest_cache/` exists, verified 2026-10-11 with `find`) | Delete them in B1 |
| The compute node does not isolate GPUs: `nvidia-smi` inside a job shows every device, and a device SLURM hands out can already hold another user's 32 GB process (job 41279 got 2.7 GB free and OOMed at the protocol's batch size) | Every GPU job calls `ar_gpu_report <MiB>` first: it logs the assigned device's free memory and exits 75 with a plain message when it is too small, so nothing is trained and the chain stops legibly |
| `sbatch` propagates the submitting shell's environment, and `/home/student` is a symlink to `/u/student` that the compute node does not resolve, so an `AR_ENV_PREFIX` or `HF_HOME` that worked on the login node can be meaningless inside a job (job 41269) | `slurm/ar/common.sh` resolves every path with `pwd -P`, and validates an inherited `AR_ENV_PREFIX` (`conda-meta`) or `HF_HOME` (`hub/`) before trusting it; the pipelines submit from the physical path |
| A SLURM output file inside a run folder is destroyed when that folder is deleted for a retry (`assoc/runs.py`) | Job logs go to `runs/<d>/logs/phase<n>/`, never into the folder the entry point writes |
| Wilt labels look swapped | Irrelevant: wilt is a pipeline check only (`datasets.md` §2.6) |
| Categories stored as numbers (BRFSS, parts of business_licenses and university) are interpolated by SMOTE into codes that do not exist (by reading the audit; not measured) | The profiler's SMOTE check measures it; the card's `text_codes` field prevents it (protocol S17, §13 G2) |

### 4.5 Type II pair selection on Adult is effectively position-based (for the report)

Measured on 2026-10-13 on the Adult seed-0 augmented frame, read-only. Audit quirk #3
(`markdowns/main_repo_audit.md:766`, "Correlation matrix is in continuous-then-categorical order but
indexed by table position") has a consequence worth stating in the report, and it is **not fixed**:
B keeps it, like every other quirk.

`create_perturbed_dataset` samples a column pair from the correlation matrix, then resolves those
indices against `df.columns`, which is a different order:

```
df.columns   : age, workclass, fnlwgt, education, education-num, marital-status, occupation,
               relationship, race, sex, capital-gain, capital-loss, hours-per-week, native-country, income
corr.columns : age, fnlwgt, capital-gain, capital-loss, hours-per-week, workclass, education,
               education-num, marital-status, occupation, relationship, race, sex, native-country, income
```

So the column that gets perturbed is not the column the correlation chose:

| Probability | the matrix's pair | the column vanilla perturbs |
|---|---|---|
| 0.0123 | (education-num, education) | `df.columns[6]` = occupation |
| 0.0080 | (marital-status, relationship) | `df.columns[10]` = capital-gain |
| 0.0069 | (sex, relationship) | `df.columns[10]` = capital-gain |

The result is that every column is perturbed at roughly the same rate rather than by correlation
(seed 0, over 3,301 Type II draws: race 245, relationship 238, capital-loss 232, occupation 230,
sex 227, age 227, education-num 225, marital-status 223, education 220, capital-gain 218,
workclass 216, native-country 213, hours-per-week 202, fnlwgt 194, **income 191**). Two things
follow for the report: B's Type II pairs are not "correlation-guided" on Adult in any meaningful
sense, and the two point-mass columns are hit ~7% of the time each purely by position, which is
what makes the Q14 guard necessary.

## 5. Implementation checklist

Mirrors `roadmap.md`. Tick each item with the date and the artifact path.

**Build (Claude Code):**
- [x] **B0 (2026-10-11):** handoff read; repo state and all 8 sha256 values verified; the code facts spot-checked with file:line; all 33 DEFAULT settings CONFIRMED as recommended; the Adult card values confirmed; Q2–Q5 answered; S74–S77 decided; the dataset list recorded. Artifacts: `docs/ar/protocol.md` §1/§9/§10.7–§10.9/§11, this file §6 and §7
- [x] **B1 (2026-10-12):** environment cloned and locked (`env/requirements.lock.txt`, sha256 `a5a42cb62820e3cb…`; ten pure additions including `mlxtend 0.23.4`, no core version changed, `pip check` clean); `slurm/ar/common.sh` (activates by prefix, resolves `HF_HOME`, defines `REPO`/`RUNS`/`RESULTS`/`CONFIGS`); run utilities `assoc/runs.py` (seeding, §2.3 manifest, `DONE`, unfinished-folder deletion); `configs/ar/datasets/adult.yaml` CONFIRMED (sha256 `3b348862e661b136…`); generic loader `assoc/{cards,data,prepare_data}.py`; Adult data for seeds 0–2 with the §3.3 counts exact (`runs/adult/data/`, committed `results/ar/adult/data_manifest.json`); G1 literal scan passes over 7 modules and 2 job scripts with an empty allow-list; env-check job 41144 on `dgx-v100-01` passed the CLAUDE.md success rule (`runs/env_check/`, 3:00); pytest 75/75; stale `__pycache__` removed. Also measured, beyond B1's scope: the §4.8 regression reproduces exactly for seeds 0–2 with the locked libraries, via the reference pipeline (§2.6)
- [x] **B2 (2026-10-12):** rules, metrics, baselines and the profiler ported into `assoc/`, dataset-agnostic (`itemize`, `rules`, `mine_rules`, `metrics`, `baselines`, `augment`, `profile`, `config`); `configs/ar/rules.yaml` = S11–S29 + S51; the §4.8 regression exact for Adult seeds 0–2 and Adult Gate 1 PASS (103/105/102); every §2.1 seed-0 check exact; function-by-function equivalence with `reference/ar/assoc_audit.py`; the profiler reproduces its Adult REFERENCE output (§13 G5); wilt DRAFT card smoked end to end (`runs/wilt/smoke/`); diabetes_UCI and BRFSS cards CONFIRMED after the user's 13 decisions, with data, rules and Gate 1 recorded. **Gate 1 fails for diabetes_UCI (all seeds) and BRFSS (seed 0), so both are marked not runnable (§13 G9); no threshold was changed.** pytest 171/171. Artifacts: `results/ar/{adult,diabetes_UCI,BRFSS}/` (data manifest, profile, rules), §2.7
- [x] **B3 (2026-10-12):** the protocol §5.2 flags added to `pretrain.py` and `DPOFeatureAndTarget.py`, the diff limited to them and each guarded so the default path passes the same arguments as before (`tests/test_vanilla_flags.py`); the order-invariant augmented-frame hash, tested against a direct `smote.generate_smote_synthetic` call; `assoc/{vanilla,train,sample,utility,privacy,score,gate2,b3_checks}.py`; the §4.8-style regression for the floor is exact at Adult seed 0 (target wMAE 0.0295, exaggeration +0.0119, retention 1.015; held-out wMAE 0.0292; real test forbidden rate 0.63%; test-side Married → Male 4,149 / 3,683); floors and real-data references committed for adult, diabetes_UCI and BRFSS; the Gate 2 evaluator gives every §9.2 outcome on hand-made tables and was smoked end to end; GPU check A (the vanilla path with no new flag) and GPU check B (the sampler, both settings) passed in job 41146; pytest 304/304. Artifacts: `results/ar/<d>/phase1/floor_and_real/`, `runs/env_check/b3_checks.json`, §2.8
- [x] **B4 (2026-10-12):** the lever check (§10.1), reproducing the REFERENCE lever count on Adult seed 0 (30 of 67 target rules have a column that fixes the consequent for ≥ 80% of region rows) and decomposing the gap with the identity exact to 1.7e-16; D1–D3 with the §7.5 efficiency metrics and the raking invariant (0 stuck, largest deviation 9.4e-05 < 1e-4 on a STAND-IN pool); `assoc/calibrate.py` ported from `reference/ar/retabsyn_calibration.py` and proven pair-by-pair equivalent to it, with **all four required C checks passing** (q = 1 exactly equals `DPOPositiveTrainer`'s loss; `pref_prob` reaches the loss through TRL 0.13; the ", " junction and EOS; GPU job 41262 moved the log-ratio +0.9879 at lambda = +1.0, 20/20 pairs); the tuning grid approved once by the user and written to `configs/ar/phase2.yaml` with its selection rule and utility guard; `assoc/gonogo.py` giving every §11 outcome on hand-made tables and recomputing the §2.1 floor exactly in a live plumbing run; pytest 418/418. Artifacts: `runs/env_check/b4_checks.json`, `slurm/ar_b4_checks-41262.out`, §2.9
- [x] **B5 complete (2026-10-24, Prompt 6).** `slurm/ar/{pipeline.sh,run_phase1.sh,run_phase2.sh}` and the twelve job scripts; `assoc/plan.py` (preflight, `--time` limits, the §8.2/§10.9 matrix, run paths) and `assoc/b5_checks.py` (the chain checker); `configs/ar/phase2_smoke.yaml` (sizes only, pinned by a test); `docs/ar/RUNBOOK.md`; every dry-run prints the full matrix and every refusal was exercised on disk; the Q14 guard and the Q15 accumulation flag added with four proofs each (`tests/test_degenerate_guard.py`, `tests/test_vanilla_flags.py`); `phase1-prereg-adult` tagged and pushed; pytest 523. **Both Adult smoke chains now pass end to end through SLURM**: Phase 1 23 of 23 checks, Phase 2 20 of 20, where the lever gate firing is reported as `ESCALATED (expected, smoke pool)` because a 300-row pool is far below the protocol's size -- outside a smoke it stays a stop. **Scope: Adult only.** Gate 1 passes for no other dataset (§2.7, Q13), so diabetes_UCI's and BRFSS's Phase-1 smokes were cancelled on 2026-10-24 rather than delay the real Adult runs; both got as far as `prepare`, A and their two A-samples on 2026-10-12, which is what a smoke of a not-runnable dataset can show. Artifacts: `runs/adult/smoke/`, `runs/adult/smoke/b5_checks_phase{1,2}.json`, §2.10

**Run (user) and report:**

| Dataset | Card CONFIRMED | Gate 1 | Prereg tag | Phase 1 run verified | Gate 2 verdict | Phase 2 run | Go/no-go |
|---|---|---|---|---|---|---|---|
| adult | yes (2026-10-11, `configs/ar/datasets/adult.yaml`) | **PASS** 2026-10-12: 103 / 105 / 102 (seeds 0/1/2) | | | | | |
| diabetes_UCI | yes (2026-10-12, `configs/ar/datasets/diabetes_UCI.yaml`) | **FAIL** 2026-10-12: 9 / 13 / 14 — **not runnable** (§13 G9); accepted as a finding (Q13 (a)) | n/a | n/a | n/a | n/a | n/a |
| BRFSS | yes (2026-10-12, `configs/ar/datasets/BRFSS.yaml`) | **FAIL** 2026-10-12: 12 / 24 / 28 — seed 0 below 20, so **not runnable** (§13 G9); accepted as a finding (Q13 (a)) | n/a | n/a | n/a | n/a | n/a |
| wilt | no, stays DRAFT by decision (pipeline check only) | 71 at seed 0, SMOKE only — never a result | n/a | n/a | n/a | n/a | n/a |

Add a row for any other dataset when its card is drafted. A dataset marked not runnable stays so
unless the user changes something in its card, which would be a new decision recorded in §7. As of
2026-10-12 (Q13, option (a)) the runnable set is **adult only**, and the two Gate 1 failures are
report findings, not something to be re-tuned.

- [ ] R: runs verified; evaluators re-run and matching; reproducibility checks; `docs/ar/report.md`; tag `ar-report-v1`

## 6. Open questions

Answered on 2026-10-11 (Prompt 1), in one message from the user: "Confirm everything as recommended, including Q2–Q5 and S74–S77. Datasets: adult, diabetes_UCI, BRFSS (wilt only as a pipeline check)." The answers below are binding and were fixed before any result exists.

| # | Question | Recommended answer | Needed by | Answer (2026-10-11) |
|---|---|---|---|---|
| Q1 | Confirm or override every DEFAULT setting in `protocol.md` §1 (including the generality settings S14–S17, S46, S56–S58, S62) and the Adult card | As written | Prompt 1 | **CONFIRMED as written.** All 33 DEFAULT settings (S01, S02, S08, S14–S17, S30–S38, S40, S42, S43, S45, S46, S52 preprocessing, S53, S54 Shape/Corr, S55–S58, S61 † readings, S62, S80–S82) are now CONFIRMED in `protocol.md` §1, as are the Adult card values |
| Q2 | Gate 2 condition (b) and the "STOP: no problem" row: the floor's own exaggeration is +0.012 for target rules at seed 0 (REFERENCE), so a model that copies the training rows could trigger GO. Should exaggeration be measured relative to the floor in both places? | Yes: use (the model's exaggeration − the floor's exaggeration) | Before `phase1-prereg-adult` | **Yes.** Exaggeration is measured relative to the floor (model − floor) in Gate 2 condition (b) and in the "STOP: no problem" row. Written into `protocol.md` §9.2; S60 no longer carries an open question |
| Q3 | Gate 2 condition (c): require retention outside [0.8, 1.25] in every seed, matching conditions (a) and (b)? | Yes | Before `phase1-prereg-adult` | **Yes.** Condition (c) requires retention outside [0.8, 1.25] in every seed. Written into `protocol.md` §9.2 |
| Q4 | Operational readings in the go/no-go (§11 †): what "privacy not worse" and "beats on cost or on held-out rules" mean | As written in §11 | Before `phase1-prereg-adult` | **As written in §11.** Privacy not worse = C's exact-copy share ≤ B's + 0.01 and C's median DCR ≥ 0.95 × B's; "beats D2/D3" = cost (C's target wMAE ≤ D2's + 0.01 while D2 acceptance < 30% and D3 duplicates > 5%) or held-out (C's held-out wMAE below both, every seed). The † readings are binding (`protocol.md` §11) |
| Q5 | Parse-failure precondition of 5% (S55) | 5% | Before `phase1-prereg-adult` | **5%** (S55, CONFIRMED). Applied as a Gate 2 precondition per table (`protocol.md` §9.1) |
| Q6 | C tuning grid (S74) | Claude Code proposes it in Prompt 5; the user approves it once; the same grid serves every dataset | Prompt 5 | **Closed 2026-10-12.** The grid was proposed in Prompt 5 and approved by the user in one message: learning rate {1e-6, 1e-5, 1e-4} × epochs {1, 3} × batch size {16} = 6 points, seed 0 only. It is in `configs/ar/phase2.yaml` and `tests/test_tune.py` pins it; it serves every dataset unchanged (S74, `protocol.md` §10.7) |
| Q7 | Second round (S75), noise gate (S76), E (S77) | One round only; the suggested Wilson-interval noise gate; no E | Prompt 1 (the batch pipeline needs them before any result) | **One round only** (S75), **the Wilson-interval noise gate** (S76: skip a target rule whose confidence on B's pool lies inside its Wilson 95% interval), **no E** (S77: dropped from the run matrix). All three CONFIRMED; `protocol.md` §10.7–§10.9 |
| Q8 | α-precision/β-recall and MIA: implement or skip | Decide before the report | Prompt 8 | Still open, by design. Decide before the report (Prompt 8). S54 keeps the status CONFIRMED / NOT SPECIFIED: Shape and Corr are confirmed, α-precision/β-recall and MIA are not |
| Q9 | Add CGM-relax (closest prior work) as an extra baseline | Only if Phase 2 is promising | After the Phase-2 runs | Still open, by design. Revisit only if Phase 2 is promising |
| Q10 | Which further datasets to build cards for, and in what order | diabetes_UCI, then BRFSS; business_licenses and university optional; wilt only as a pipeline check (`datasets.md` §3). Supersedes the earlier answer "only if Phase 2 is promising" (decision log, 2026-10-11) | Prompt 1 | **adult, diabetes_UCI, BRFSS**, with **wilt as a pipeline check only**. business_licenses and university stay optional for Prompt 7 (BD) |
| Q12 | **`mlxtend==0.25.0` (S80, S20) cannot be installed:** it requires Python >= 3.11, and `retabsyn_ar` is Python 3.10.21 (cloned from `retabsyn`, which runs vanilla A and B). The newest version available for 3.10 is 0.24.0 | Install `mlxtend==0.24.0`. Between 0.24.0 and 0.25.0 the only `frequent_patterns` changes are an `n_jobs` argument for `apriori` and stricter `min_support` validation for `apriori`/`fpgrowth`/`fpmax`/`hmine`; `association_rules` has no listed changes. The protocol uses `fpgrowth` with `min_support=0.02` (inside the valid `(0, 1]` interval) and `max_len=3`, so neither change affects our path. 0.24.0 also added the scikit-learn 1.8.0 / pandas 2.3.3 compatibility this env needs. The §4.8 regression is the proof: if the seed-0–2 counts do not reproduce exactly, stop and ask. Rebuilding on Python 3.11 is not proposed, because it would change the torch/transformers/trl builds that define vanilla | Prompt 3 (B2), before any mining code runs | **Settled 2026-10-12: use `mlxtend==0.23.4`.** The user confirmed 0.24.0, but 0.24.0 is also uninstallable here (it requires scipy >= 1.16.3, which has no Python 3.10 build); 0.23.4 is the newest that resolves against the pinned stack. Equivalence is measured, not assumed: the §4.8 regression reproduces exactly on all three seeds (§2.6). S20 and S80 updated |
| Q13 | **Gate 1 fails for both study datasets** (diabetes_UCI 9/13/14; BRFSS 12/24/28, seed 0 below the threshold of 20). By §13 G9 both are reported and stopped, and no threshold may change. Only adult is runnable into Phase 1 | Not Claude Code's call. The options are: (a) accept it — report "no soft-rule headroom at N = 1,000" as a finding and run Phase 1 on adult only; (b) raise `n_train` for those two cards (a card change, so a new decision, and it must be made before their prereg tags; it is adaptive, because it follows a Gate 1 result); (c) choose a different study dataset (business_licenses or university, through Prompt 7). Recommended: (a) now, with (b) or (c) as a separate, explicitly recorded decision | Before any prereg tag for a study dataset | **Answered 2026-10-12: option (a).** The Gate 1 results stand as recorded: diabetes_UCI and BRFSS are not runnable at N = 1,000 and will be reported as findings. No threshold and no `n_train` change. Phase 1 proceeds with **adult only** for now; another dataset may be added later through Prompt 7 (roadmap BD) |
| Q14 | **Vanilla B cannot build its pairs** (two degenerate cases in `create_perturbed_dataset`).** `DPOFeatureAndTarget.py:242` calls `np.random.choice(other_quantiles)` with an empty list whenever a numeric column's `pd.qcut(col, Q=10, duplicates='drop')` collapses to a single bin. On the SMOTE-augmented Adult frame that is `capital-gain` and `capital-loss` (over 90% zeros): seeds 0 and 2 collapse both, seed 1 collapses `capital-loss`. So B crashes on **every Adult seed**, at pair construction, before the first optimiser step — a full 50-epoch run fails identically, and Adult is the only runnable dataset (Q13). diabetes_UCI and BRFSS have no such column. The public code never met this because the authors' own `data/adult.csv` drops `fnlwgt`, `capital-gain` and `capital-loss` (§4.1), while S01 keeps all 15 UCI columns | Not Claude Code's call: every route touches a protected file or a binding setting. (a) **Add one guard to `DPOFeatureAndTarget.py`**: when a column's quantile bounds give fewer than two bins, leave that column unperturbed for that pair and count it. Identical behaviour wherever vanilla does not raise, so B stays the vanilla baseline everywhere it can run; cost: a new entry in protocol §5.2, a decision-log entry and a deviation line in the report. (b) Treat such a column as categorical in the same place (vanilla's own `len(unique) <= 15` branch: draw a different existing value) — also a vanilla edit, and it changes the kind of perturbation for those columns. (c) Add `capital-gain` and `capital-loss` to the Adult card's `drop_columns`, as the authors' file did: no vanilla edit, but it changes S01 and the Adult card, so the committed rules, bins, forbidden pairs and floors must all be re-made and the preregistration re-done. (d) Set `--perturb_target_prob 1.0`: no vanilla edit, but it drops Type I/II correlation pairs entirely and so changes S34 and what B is. **Recommended: (a)** — the minimal change, bit-identical on every path where vanilla runs today, and it keeps the data, the rules and the preregistration intact | Before any Phase-1 run of model B | **Answered 2026-10-13: option (a).** The guard is in, as `--allow_degenerate_perturbation`, default OFF so unflagged vanilla still raises; all our B runs pass it. Fallback: leave that column unperturbed for that pair, no draw consumed. Every run's manifest records the firings and the `chosen == rejected` counts split by cause (the guard vs quirk #2). All four proofs are in `tests/test_degenerate_guard.py` and `test_vanilla_flags.py`. Recorded as a **deviation** in protocol §5.2 and §4.3; it changes no threshold and no setting, so `phase1-prereg-adult` stands and was neither moved nor recreated |
| Q15 | **B does not fit on a V100 at S34's batch size for long rows.** BRFSS's B got through pair building and then raised `torch.OutOfMemoryError` in its own first training step: our process held 31.36 GB of the 31.74 GB device and asked for 5.15 GB more (job 41329, SMOKE). DPO keeps four forward passes per step (policy and reference, chosen and rejected), and GPT-2's 50,257-wide logits at 273 tokens x batch 64 are about 3.5 GB each, so S34's per-device batch of 64 cannot fit long rows. Adult's rows are 142 tokens, about half that, and were never reached because of Q14. diabetes_UCI (333 tokens) would be worse than BRFSS | Not Claude Code's call, and **not urgent**: both datasets that hit it are already not runnable (Q13), so this blocks only their smoke tests and any dataset added through Prompt 7. The options are: (a) add `--gradient_accumulation_steps` to the protocol §5.2 flag list and keep S34's effective batch of 64 (8 x 8, say), which is the same optimiser step up to floating point and leaves the setting intact; (b) lower `--batch_size` for long-row datasets, which changes S34 for those datasets; (c) accept that B needs a larger GPU for rows above about 200 tokens and record it. Recommended: (a) if a long-row dataset is ever run, (c) otherwise | Before any Phase-1 run of a dataset whose rows are longer than Adult's | **Pre-approved 2026-10-13, conditionally: option (a), but only if Adult's B itself runs out of memory.** Then add `--gradient_accumulation_steps` (default unset = vanilla) and run per-device batch 32 x 2 steps, so S34's effective batch stays 64, logged as a deviation. Nothing changes otherwise, and nothing was changed for Q15 in Prompt 6: Adult's B trained without it |
| Q11 | Each chosen dataset's open card decisions (`datasets.md` §2) | Settled with profiler evidence in Prompt 3 (later datasets: Prompt 7) | Before that dataset's prereg tag | **Answered 2026-10-12 (Prompt 3):** all 13 items of the card decision list as recommended. diabetes_UCI and BRFSS cards are CONFIRMED; wilt stays DRAFT. Details in §7 |
| Q16 | **Vanilla quirk #1 makes B unusable on Adult: it drops the `", "` separator and four rows in five fail to parse (0.8005 model, 0.6343 default, against the 5% precondition S55).** The cause is measured, not inferred (§2.12): the DPO pairs join prompt and completion with nothing between them (`DPOFeatureAndTarget.py:316-332`, audit §8.2 #1), so DPO teaches the model that the token after a value is the next column name. B's mean P(`","`) at a boundary falls from A's 0.9333 to 0.7238, and to 0.142 at the first boundary. Gate 2 therefore stops at §9.1 and Phase 2 cannot start. Our C already fixes the quirk (`assoc/calibrate.py:86,90`), so B-vs-C would partly compare formatting, not calibration | Not Claude Code's call: every route touches a protected file or ends the experiment. (a) **Report it and stop for Adult** — "the published ReTabSyn DPO stage destroys GReaT's row format at N = 1,000" is a real finding, but no dataset then reaches Phase 2 and the calibration question is never tested. (b) **Add a §5.2 flag that joins prompt and completion with `", "`** (default OFF = vanilla, exactly the Q14 pattern), retrain B on seed 0 and re-run its two samples, the score and Gate 2, logged as a second deviation; about 35 min of GPU plus about 1h45 of CPU. (c) **Both** — keep the broken B as a reported finding and run the fixed B as the baseline C is compared against. Recommended: **(c)**. (a) alone throws away the experiment over a formatting bug the authors' own 12-column Adult file never exposed, and the fix is smaller and better evidenced than Q14's, which the user approved | Before anything else runs for adult | **Open.** Raised 2026-10-25 after the seed-0 run |

## 7. Decision log

Append entries; never edit past ones.

| Date | Decision | By | Notes |
|---|---|---|---|
| 2026-12-13 | **Old watcher deleted** (the user: "delete obsolete stuff"). `~/.ar_watch/` (watch.sh, its state, lock and Dec 2-3 logs) belonged to the submit-everything model that the two-job limit ended; there was no cron entry left. Its table script, the source of `docs/ar/results/results_paper_datasets.md` and `results/ar/paper_datasets_abc.csv`, is kept as `results/ar/paper_datasets_abc_table.py`, unchanged apart from its docstring. The PDFs at the repository root stay untracked (`*.pdf` in `.gitignore`) | the user / Claude Code | |
| 2026-12-13 | **New branch `exp/ar-paperexp` and the job scripts adapted to the post-maintenance SLURM, with no job submitted** (the user: "we are not starting anything to run as of now ... what i want is the repo ready to run ... No job scheduling ... branch out ... ar-paperexp"). Rules from `HPC Manual.pdf`: four mandatory fields, at most two jobs per user, no computation on login nodes, no CPU-only jobs on high-end GPU nodes. Changes: (1) every `slurm/ar/*.sbatch`: GPU jobs `--partition=dgxv100` (node `dgx-v100-01`, 4 CPUs, `--gres=gpu:1`); CPU jobs `--partition=p100-standalone`, `--gres=gpu:0`, 8 CPUs, no nodelist; `--ntasks=1` and a PROPOSED `--mem` (16G or 32G) everywhere. Time limits unchanged (`assoc/plan.py` `JOB_MINUTES`). (2) `common.sh`: `/share/apps/anaconda3` is missing on every node, so without `conda.sh` the env's `bin/` is put first on `PATH` (verified on `cse-node010` and the V100 before the no-jobs instruction). (3) One-at-a-time chain (`chain_lib.sh`, `chain.sh`, `pipeline.sh` `AR_SUBMIT_MODE=chain` by default; `direct` keeps the old `afterok` mode): a failure halts the chain and `chain.sh resume` retries the failed step; jobs submitted from a job drop the parent's `SLURM_*` and GPU variables. (4) `cpu_task.sbatch` for tests and checks. (5) `RUNBOOK.md` §0, §3–§5 and `CLAUDE.md` Cluster updated. No experimental setting changes; vanilla files untouched | the user / Claude Code | `tests/test_chain.py`, `tests/test_pipelines.py`. Disclosure: before the manual was read, the full pytest (about 11 min) and the results-table script ran on the login node; afterwards only the quick chain/pipeline tests (seconds) did |
| 2026-12-13 | **Docs regrouped, nothing deleted** (the user: "make it well structured ... do not do a lot of drastic changes ... need no info loss"). `git mv` (history kept): `docs/ar/{results,results_preface,results_v2,results_v2_preface,results_paper_datasets}.md` → `docs/ar/results/`; `docs/ar/{history,prompts}.md` → `docs/ar/notes/`. New: `docs/ar/README.md` (map of every document, with the old → new path table) and `docs/ar/notes/explanations.md` (the thread's plain-language answers by topic, each number with its source file; untraceable numbers left out). Live mentions updated (`roadmap.md`, `notes/history.md`, the deck template's footer) and the watcher's output path (`~/.ar_watch/`, outside the repo). **Not moved, on purpose:** the per-dataset `docs/ar/<d>/` and `results/ar/<d>/` (the code writes them), the binding docs CLAUDE.md names, `slides/` and the posters (their generators use fixed paths), `report_v2.md` (the user's uncommitted edits), the vanilla files at the root. Older entries in this file keep the old paths, as the log is append-only; `docs/ar/README.md` maps them | the user / Claude Code | |
| 2026-12-13 | **Disk cleanup in the repo, 1.5 GB, plus `git gc`** (the user: "delete all", after a list of what was safe). Deleted: tokenizer/vocab/merges/`training_args.bin` left in the 152 model folders whose weights were already gone (733 MB); `runs/adult/phase1/s0/B_quirk1/model` (498 MB, so the Q16 broken-B model can no longer be probed; its samples and scores stay); the 14 `pairs.jsonl` of the Adult C-joint diagnostics (numbers stay in `results/ar/adult/diagnostic/cjoint/`); `datasets/{BRFSS,diabetes_UCI,business_licenses}` and `runs/{BRFSS,diabetes_UCI}` (their cards now point at missing data; `results/ar/BRFSS/` and `results/ar/diabetes_UCI/` stay); `runs/env_check` except `b4_checks.json`, the manifests and `DONE`; `__pycache__`, the ignored Oct job logs in `slurm/`, `env/clone_log.txt`, three reference PDFs in the repo root. `git gc`: `.git` 157 MB -> 18 MB, no history changed. **Kept on purpose:** the 30 B model files of the paper datasets (C starts from B and has not run there), churn's 3 C models, shoppers s2 A (crash undiagnosed), and every sample, score, pool, rule and data split. Outside the repo: `~/ReTabSyn_fd_archive` (15 GB) deleted at the user's request. 115 GB free afterwards. Note: the paper-datasets batch is not running (no SLURM jobs, no watcher cron line; last watcher log 12-03 14:28) | the user / Claude Code | |
| 2026-12-03 | **shoppers B seed-2 sampling segfaults (exit 139), now 4 times; diagnosis queued** (the user: "check the reason for crash"). Facts: the default setting dies after batch 30 with exactly 2,103/10,000 valid rows in both attempts, on GPU 14 (Nov 29) and GPU 3 (Dec 3), so it is deterministic and not one bad GPU; the B s2 weights are finite; seeds 0 and 1 sample fine. Ruled out on the login node (CPU): `pd.to_numeric` on extreme strings (100,000-digit numbers, 3,000 repeated "1.", huge exponents) never crashes (pandas 2.3.3, numpy 2.2.6). Left: `generate()` on the GPU or token decoding. Jobs 47400 (default) and 47401 (model) rerun the same command with `PYTHONFAULTHANDLER=1` (no code change) to print the crashing line; they wait for the V100 node, down+drained since 02:17 ("Kill task failed"). Also: the 6,000-row train_A failures at 01:28-01:31 were CUDA out-of-memory on GPU 3, which held a stuck 17 GB process of another job. Watcher v5 commits and pushes the results table whenever any new score lands | the user / Claude Code | |
| 2026-12-03 | **Unattended completion through the cluster maintenance** (the user: "keep pushing them please and make sure everything completes"). Watcher v4 at `~/.ar_watch/watch.sh` (outside the repo), started every 10 min by cron under `flock`, so it survives the session ending and a login-node reboot. It cleans weights as before, relaunches a setting whose chain broke (at most twice; finished steps are skipped by `DONE`), and when a setting finishes A+B or C it regenerates `docs/ar/results_paper_datasets.md` + `results/ar/paper_datasets_abc.csv` and commits and pushes only this run's result paths to origin/exp/ar-v2. It removes its own cron line when all 12 settings are done. Log: `~/.ar_watch/watch.log` | the user / Claude Code | |
| 2026-12-03 | **Paper datasets: C on all rules only; "C, 20 rules" dropped for now** (the user: "only queue for the basic C and not the 20 rules thing ... the priority is to finish ABC for these first"). All queued C_greedy20 jobs cancelled (none had started). New launcher option `run_phase2.sh --after <job>` (the pools wait for that job; default no dependency, unchanged): Phase 2 queued for shoppers and bean now, and for shoppers_n6000 / bean_n6000 behind their train_B arrays (47060, 47079), so the whole A -> B -> C chain of all 12 settings sits in SLURM. Also deleted at the user's request: `~/gguf-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf` (22 GB), 94 `pairs.jsonl` of finished settings (0.9 GB), Python caches. 99 GB free | the user / Claude Code | commit 2009787 |
| 2026-12-02 | **Paper-datasets batch: the disk filled on 2026-11-30 04:38 and killed the running jobs** (shoppers_n6000 train_A s0-s2, bean_n6000 train_A s0-s2, bean gate2; their logs end mid-run, one never got a log file). Cause: the watcher removed `trainer_great/` from the wrong folder (`jobs/A_s<k>/`, the real one is `phase1/s<k>/A/`, 1.5 GB per seed) and had stopped when the Claude session ended, so Phase 2 was never submitted. Separately, shoppers sample_B s2 (model and default) segfaulted on 2026-11-29 (exit 139, 26 s in; B s2 weights checked: 148 tensors, all finite), resubmitted once. Fix: `trainer_great/` removed where A has DONE (30 folders, 45 GB); A's weights removed where A is done and scored (9 settings, 26 GB; C trains from B, `calibrate.py`); 12 GB free -> 64 GB. The stuck jobs of shoppers, shoppers_n6000, bean_n6000 cancelled; shoppers' seed-2 B sampling chain and bean's gate2 resubmitted; Phase 1 resubmitted for shoppers_n6000 and bean_n6000; Phase 2 `--abc-only` submitted for churn, htru2, magic, wilt, obesity, churn_n6000, htru2_n6000, magic_n6000. Watcher v2 runs detached with the right path | Claude Code | |
| 2026-11-28 | **The paper datasets run A, B and C only** (the user: "i do not want the D anywhere what i want is A B C"; then "go"). New launcher option `run_phase2.sh --abc-only`: the pools, C and C_greedy20, each sampled and scored; no lever check, no D1-D3, no go/no-go. Without the option the chain is unchanged (dry run on credit_default: the same 24 jobs as the 2026-11-08 record). Phase 1 queued for all 12 settings; Phase 2 is submitted per setting by a watcher once its Phase-1 scores and Gate 2 note exist, with adult's selected point and C_greedy20, as in §2.44. Each setting's model weights are deleted once all its C scores are in; samples and scores are kept | the user / Claude Code | commit 57ac455 |
| 2026-11-28 | **Model weights of the finished runs deleted to free disk** (the user: "clear up all the things that will not be needed"). 150 files, 74.7 GB: every `model.safetensors` / `model.pt` under `runs/` for adult, adult_n6000, bank, bank_n6000, hotel, hotel_n6000, acs_income, acs_income_n6000, census_kdd, census_kdd_n6000, credit_default, credit_default_n6000 and mushroom (A, B, C, C_greedy20, C_single). Each file's stage folder had `DONE` and every score was already in `results/ar/`; the queue was empty. Kept: `B_quirk1` (with its weights), all samples, pools, pairs, scores, manifests and `.cache/huggingface`. Also `pip cache purge` (3.9 GB). Free disk 12 GB → 86 GB. These runs can no longer be resampled without retraining | the user / Claude Code | |
| 2026-11-24 | **The ReTabSyn paper's datasets added** (the user: "yes run GO !"). Cards CONFIRMED: bean, churn, htru2, magic, shoppers at 1,000 + SMOTE and 6,000 (`_n6000`); obesity and wilt at 1,000 + SMOTE only (too few rows for a 6,000 pool). Liver and titanic skipped: too small. wilt's card changed from a DRAFT pipeline check to a study card; its labels look swapped against UCI and are kept as in the paper's file. G1 test allowances: "SMOKE" (obesity's column vs the SMOKE label) and "noise" (htru2's class vs comment prose). Data prepared and rules mined; Gate 1 PASS except churn seed 2 (19 target rules), a note only | the user / Claude Code | commit 911f642 |
| 2026-11-09 | **All twelve settings complete (six datasets × {1,000 + SMOTE, 6,000 real rows}, each with C on all rules and "C, 20 rules").** No dataset swapped: credit_default's C with all rules is below zero on every seed, but "C, 20 rules" closes 42-49% there, so whether to replace it is left to the user | Claude Code | §2.44 |
| 2026-11-07 | **Both settings for all six datasets; mushroom replaced by credit_default.** The user: "we need the results for all the datasets ... 1000 + Smote / 6000 for all 6 and then using all/20 rules", and "if dataset does not do well we can just change that dataset". Mushroom is the one dataset where C fails (share closed -3% all rules, -6% 20 rules, held-out -18 to -20%; §2.42), so the user chose to replace it with UCI Default of Credit Card Clients ("Replace with Credit Default"). Mushroom's result stays recorded as a case where C fails. New CONFIRMED cards hotel_n6000, acs_income_n6000, census_kdd_n6000 (base card + n_train 6000, n_aug 0); each run reuses adult's selected C point | User + Claude Code | `datasets.md` §2.11 |
| 2026-11-07 | **Disk: 48 C and C_greedy20 model weight files and 3 smoke folders deleted** (23 GB + 9.4 GB: `runs/*/phase2/s*/{C,C_greedy20}/model/model.safetensors` for adult, bank, adult_n6000, bank_n6000, hotel, acs_income, census_kdd, mushroom; `runs/{bank,bank_n6000,adult_n6000}/smoke`), approved by the user ("Smoke tests + C weights"). Samples, scores, configs and results kept; 47 GB free afterwards | The user, Claude Code | |
| 2026-11-07 | **Disk: the 27 Adult C-joint diagnostic model files deleted** (`runs/adult/diagnostic/*/**/model/model.safetensors`, 498 MB each, 13.4 GB), approved by the user ("Yes, delete them") when 8.3 GB was free and the queued census_kdd Phase 2 and mushroom B + Phase 2 needed about 7.3 GB. Samples, scores, manifests, scripts and logs in those folders are kept; the numbers stay in `results/ar/adult/diagnostic/cjoint/`. Mushroom's `trainer_great` (3 seeds) also removed after A finished | The user, Claude Code | `runs/adult/diagnostic/` |
| 2026-11-07 | **Six datasets in all: census_kdd and mushroom added** (the user: "ig we need to have like 2 more datasets as in total of 6 datasets to show that the parameters we are focussing on are getting worse ... start the run for two new most suitable datasets"). Chosen by Claude Code: census_kdd (already CONFIRMED, 340-380 rules per seed) and mushroom (a different domain; its DRAFT card's two decisions taken as recommended: codes as words, stalk-root dropped; Gate 1 PASS 1,936 / 1,974 / 2,066). Both run Phase 1 and Phase 2 (C and C_greedy20, adult's selected point), original setting. census_kdd jobs 44635-44653, mushroom 44659-44677; watchers remove each new run's `trainer_great/` once its A is DONE and chain Phase 2. **Disk: the 12 leverage C_top20 model checkpoints deleted (5.7 GB), approved by the user**; their samples, scores and results stay. acs_income's own `trainer_great/` (4.2 GB) removed as well, the kind the user approved on 2026-11-06 | User + Claude Code | `datasets.md` §2.9, §2.10 |
| 2026-11-06 | **Two extra datasets only: hotel and acs_income** (the user: "we were going to do 2 more datasets other than adult and bank"; ACS Income chosen over Census-KDD). census_kdd stays prepared and committed but is not run. **The 13 `trainer_great/` resume checkpoints in finished Stage A runs deleted** (19 GB; user approved); the trained A models are kept. acs_income Phase 1 submitted, jobs 44547-44565; Phase 2 (C and C_greedy20, adult's selected point) chained by a watcher | User | §2.39 |
| 2026-11-06 | **acs_income and census_kdd cards CONFIRMED** (the user, 2026-11-05: "try out these datasets ... queue them in", then "yes to both" for converting the ARFF and tar.gz sources to CSV once with a recorded script, ACS codes as words, dropping OCCP and POBP, income > $50,000, Census-KDD adults only). Defaults taken without a further question: ACS also drops ST (not one of the ACSIncome task's ten features); Census-KDD keeps 13 columns (`datasets.md` §2.9). Rules mined, Gate 1 PASS on both. GPU runs wait for disk space | User + Claude Code | §2.39; `datasets.md` §2.8, §2.9 |
| 2026-11-06 | **Disk: the 12 Stage C tuning-grid checkpoints deleted** (`runs/{adult,bank}/phase2/s0/tuning*/*/model`, 480 MB each, 5.8 GB), approved by the user ("yes to both", 2026-11-05). Their `tuning_point.json`, samples and the selections stay; nothing reported used them. The earlier 13 GB estimate was wrong (1.1 GB per checkpoint assumed). Asked next: delete the 13 `trainer_great/` resume checkpoints in finished Stage A folders (1.4 GB each, about 18 GB) to fit acs_income and census_kdd | User | §2.39 |
| 2026-11-05 | **hotel card CONFIRMED** (Hotel Booking Demand): the user asked to try it ("try out these datasets, queue them in") and the recommended defaults were taken | User | `datasets.md` §2.7; §2.38 |
| 2026-11-03 | **bank_n6000 and C_top20 results recorded (ACTUAL, three seeds).** Without SMOTE, DPO's damage on Bank grows (B 7.3× the floor, 49% hardened); C closes 16%, C_top20 26% (better on every seed); neither helps held-out rules. Gate 2 and go/no-go STOP on preconditions (notes). The v2 experiment is complete on both datasets | Claude Code | §2.35; `docs/ar/results_v2.md` |
| 2026-11-02 | **Bank v2 approved: `bank_n6000` (6,000 real rows, no SMOTE), with C and C_top20 exactly as on `adult_n6000`.** C and C_top20 reuse bank's own selected grid point (`results/ar/bank/phase2/tuning_selection.json`: lr 3e-5, 1 epoch, batch 16), as adult_n6000 reused adult's. Rules mined; Gate 1 PASS 348 / 333 / 311 | User | `datasets.md` §2.1b |
| 2026-11-02 | **adult_n6000 and C_top20 results recorded (ACTUAL, three seeds).** DPO's damage persists without SMOTE (B 5× the floor). C closes 33% of B's gap at 6,000 rows, C_top20 43%, with lower exaggeration and better exception retention. Gate 2 GO; lever check escalate (seed 0, 0.541); go/no-go STOP on preconditions (D2 rows, the lever note). All three are notes, not deciders. Bank is not run yet: it waits for the user | Claude Code | §2.34; `docs/ar/results_v2.md` |
| 2026-11-02 | **v2 arms approved (the professor's feedback): `adult_n6000` and the C variant `C_top20`.** One extra arm beside `adult`, which is unchanged and tagged `results-v1-adult-bank`. The arm has 6,000 real training rows and no SMOTE (S05, S06, S33 via the new card field `split.n_aug: 0`), with the full Phase 1 and Phase 2 pipeline. C is trained twice from the same B: all target rules (C) and the 20 with the largest training-side leverage (`C_top20`, S71 `pairs.top_k`). Both are scored on every rule. C reuses adult's selected point (lr 3e-5, 1 epoch, batch 16); no new tuning grid (S74). Closed itemsets rejected (§2.33). Bank waits for Adult's result. Work on branch `exp/ar-v2` | User | §2.33; protocol S05, S33, S71, S74; `datasets.md` §1, §2.1a |
| 2026-11-02 | **New card field `split.n_aug`** (a protocol change, approved with the arm above). Absent = vanilla's dynamic -114514, so adult, bank and every other card behave exactly as before; all 573 earlier tests pass unchanged | User + Claude Code | `assoc/cards.py`, `tests/test_v2_arms.py` |
| 2026-10-28 | **Gates are checks, not deciders.** Every stage runs on every dataset whatever any gate says; verdicts are computed as before and reported as one-line notes beside the results. Thresholds unchanged; verdicts never edited | **The user** | §2.29, CLAUDE.md, protocol §9-§10, §13 G9 |
| 2026-10-28 | **Adult go/no-go with joint C: `STOP: precondition failed`, now without C among the reasons.** B's parse failure (0.0679 / 0.1454 / 0.0868) and D2/D3's, which reuse B's pool, are above S55's 0.05, and D2 has 149-174 rows; joint C itself passes the precondition on every seed (1.8-2.6%), where the original C did not. No §11 outcome is issued (§9.1) | the protocol | `docs/ar/adult/phase2.md`, `results/ar/adult/phase2/gonogo.json`, §2.28 |
| 2026-10-28 | **Sampler parser fixed to accept exactly what `pd.to_numeric` accepts; bank seed 0 resubmitted once.** Job 43293 (bank B/model seed 0) crashed building samples.csv on the value "8_9": `float()` reads it as 89 (digit separators), `pd.to_numeric` refuses it. Same class as the "4E2106" fix of 2026-10-25; the parser now validates with the converter `typed_frame` uses, so the two cannot disagree again. No saved table is affected (any such value would have crashed its typing). Failed folder (no DONE) removed; sample 43312 -> score 43313 -> gate2 43314 resubmitted, seeds 1 and 2 untouched | Claude Code (an ordinary cause, one resubmission, CLAUDE.md) | `assoc/sample.py`, `tests/test_sample_parser.py` |
| 2026-10-28 | **Bank CONFIRMED and its Phase 1 launched.** The user accepted the recommended card decisions. The Phase-1 smoke exposed that drop_columns were not removed from Card.columns and the type lists (0 valid sampled rows); fixed centrally with tests, rules unchanged, smoke re-run and passing. Tag `phase1-prereg-bank` | The user (decisions), Claude Code | §2.27 |
| 2026-10-28 | **Dataset search: bank and mushroom drafted, both pass a Gate-1 pre-check (SMOKE).** Gate 1 counts 154 / 133 / 146 (bank) and ~2,000 per seed (mushroom) against the threshold of 20. DRAFT cards with the open decisions marked; confirming them is the user's (roadmap BD). Fixed a drop_columns bug in assoc/data.py | Claude Code (search, pre-check); decisions pending with the user | §2.26 |
| 2026-10-28 | **C-joint is method C (S71 joint mode, user).** Integrated in `assoc/calibrate.py` with a mode switch (single mode kept for reproduction), C-joint's grid in S74 plus a sampling guard, 13 new tests including a byte-for-byte rebuild of the validated pairs. The confidence range is kept (0.5 mining floor, Gate 1 window [0.6, 0.97]); the >= 0.8 band is reported separately for the mentor. The original C's outputs are preserved under `*_single` names and Adult's Phase 2 is re-run with joint C | The user (decision), Claude Code (implementation) | §2.24, protocol S71/S73/S74/S76, §10.6-§10.7 |
| 2026-10-27 | **Tuned C-joint passes its coin-flip control (0.0108 < 0.0269), but not cleanly.** About a fifth of the tuned point's training-side gain is reproduced by coin-flip pairs (the untuned point's control reproduced ~6%). Test side: the calibration accounts for ~42 / 34 points of the 54% / 44% target / held-out repair. At the untuned point the calibration costs no utility against its control (88% vs 88%) | Claude Code | §2.23 |
| 2026-10-27 | **Tuned C-joint recorded, and its coin-flip control fixed before it runs.** Tuned point (12,000 pairs, lr 3e-5, 1 epoch) passes the bar on all three seeds, with a utility trade-off (§2.22). Control: the same 12,000 pairs per seed with the preferred row chosen by a fair coin, same training. The tuned point improved training-side target wMAE on B by 0.0538 on average; its gain is attributed to the calibration only if the control's mean improvement is below half of that, **0.0269** | Claude Code (the user: "do the next natural thing") | §2.22, `runs/adult/diagnostic/Cjoint_tunedflip_s*/` |
| 2026-10-27 | **C-joint tuning grid fixed before it runs.** Seed 0 only: pairs {4000, 12000} x lr {1e-5, 3e-5} x epochs {1, 3}, 8 points; beta 1.0, lambda_reg 0.1 (S72, unchanged; beta 1 is also what makes the optimum pi_B * w), batch 16. Sampling guard: --max-batches 300 --allow-short, so a point that cannot give 10,000 valid rows in 30,000 sequences is ineligible. Selection = `assoc.tune.select` unchanged: lowest training-side target wMAE among points whose utility on the training rows is within 0.01 of B's 0.8540; the test split is not read. The selected point is then trained fresh on seeds 0, 1 and 2 and scored; seeds 1 and 2 are the clean test, seed 0 is optimistic because it chose the point. Reported against untuned C-joint (1 epoch) and the unchanged one-third bar | The user ("do the next natural thing"), Claude Code | `runs/adult/diagnostic/Cjoint_tune_s0/` |
| 2026-10-27 | **C-joint passes its coin-flip control.** Same pairs with a random preferred row improve on B by 0.0021 / 0.0011 on average, against C-joint's 0.0359 and the pre-committed threshold of 0.018, so the gain is due to the calibration weights. The mix check confirms the mechanism on seeds 0 and 1, not on seed 2 | Claude Code | §2.21 |
| 2026-10-27 | **Coin-flip control for C-joint, criterion fixed before it runs.** Same pairs as C-joint on each seed (same two rows, same strength q), but which row is chosen is decided by a fair coin, so the pairs carry no calibration information; same training (lr 1e-5, 1 and 3 epochs, beta 1.0, lambda_reg 0.1, batch 16) and sampling. On the training-side target wMAE, C-joint improved on B by 0.0359 on average over the three seeds at both points. **C-joint's gain is attributed to the calibration only if the control's mean improvement over B is below half of that, 0.0180 (1 epoch) and 0.0179 (3 epochs).** If the control reaches that, the claim that the raking weights do the work is withdrawn. Also a CPU check, decided in advance: the lever-check decomposition on C-joint's rows should show the mix term shrinking far more than the within term | The user ("start it"), Claude Code (design, run) | `runs/adult/diagnostic/Cjoint_flip_s*/` |
| 2026-10-27 | **Phase 2 go/no-go recorded as `STOP: precondition failed`** (B's, C's and D2/D3's parse failure above 0.05 on every seed, as at Gate 2), and the beta 0.1 diagnostic on the original C recorded: wMAE 0.3052 against B's 0.1353, so beta does not rescue it | Claude Code | §2.20 |
| 2026-10-26 | **C-joint result recorded: passes the pre-committed bar on seeds 0 and 1, misses it narrowly on seed 2.** Improves on B on every seed and point (target and held-out wMAE, parse failure), keeps 71-101% of DPO's utility gain, beats the original C everywhere. Seed 2 closes 19% / 30% of the training-side gap against the 33% bar; the bar is not moved. EXPLORATORY: Gate 2 not GO and the method was designed after seeing Phase 2 results. Also corrected: §2.16's "structurally impossible" (D3 works) and §2.18's deleted-support mechanism | Claude Code (runs, analysis); the user authorised the variant ("make C work") | §2.19, `results/ar/adult/diagnostic/cjoint/` |
| 2026-10-26 | **C-joint launched (EXPLORATORY), success criterion fixed before any result.** Diagnosis: C turns the raking solution into single-column pairs at real-row contexts, which can only tilt P(value | context); it drops the composition (mix) half of the solution that D3 keeps, and D3 works (seed 0/1 target wMAE 0.034, held-out gap closed 60%/83%). C-joint keeps C's pool, rules, targets, raking and trainer, and changes only the pairs: two of B's seed-0 pool rows sharing the sampler's start prompt `age is <a>,`, the higher-weighted row chosen, q = sigmoid(|log w_i - log w_j|), cap 3, 4,000 pairs (89 capped). The weights reproduce D3's exactly (max deviation 0.008280, ESS 0.1403). At the DPO optimum (beta 1) pi is proportional to pi_B * w. Two points declared in advance, both to be reported: lr 1e-5 x {1, 3} epochs, beta 1.0, lambda_reg 0.1, batch 16 (job 43114). **It counts as working only if, on the tuning's own training-side metric, target wMAE is below 0.103** (one third of B's gap to A closed: B 0.1353, A 0.0381; every grid point of C was 0.1436-0.1582, i.e. worse than B), **and then, on the proper score, held-out wMAE falls below B's 0.1205 and parse failure stays below B's 0.0679.** One seed only; it is a pointer, not a verdict | The user ("make C work"), Claude Code (design, run) | `runs/adult/diagnostic/Cjoint_s0/` |
| 2026-10-26 | **S74 deviation: learning rate 1.0e-4 removed from the tuning grid.** It diverges rather than calibrating -- train_loss 2.112 against 0.47-0.70 at every other point, and 0 valid rows in 331,000 sampled sequences (100% `missing_columns`). A point that emits no parseable row cannot be scored and is not a hyperparameter candidate. The grid is now [1.0e-6, 1.0e-5] x [1, 3] x [16], four points, in both `phase2.yaml` and `phase2_smoke.yaml`, with a test pinning 1.0e-4 out. The user was shown the collapse and three options (extend the wall clock, cut the point, or salvage) and chose to act on the recommendation. No threshold moved and no result was reinterpreted; the divergence is recorded as a finding | The user (authorisation), Claude Code (measurement, change) | §2.18, protocol §1 S74, `configs/ar/phase2.yaml` |
| 2026-10-26 | **Prediction in §2.15/§2.17 falsified, and recorded as such.** C was predicted to fix the no-Z rules and fail on the mix rules, with a ceiling of 54/62/75% from the lever decomposition. Measured on seed 0: mix improved (0.1446 -> 0.1410), no-Z got worse (0.1636 -> 0.1722), and no point improved on B at all. The prediction is left standing as made and corrected in §2.18 rather than edited | Claude Code | §2.18 |
| 2026-10-26 | **Adult Phase 1 closed on three seeds, and C launched under `--exploratory`.** Gate 2 recomputed over seeds 0-2 in one pass (the per-seed jobs had each overwritten the report): `STOP: precondition failed`, all six B arms over S55's 0.05 parse ceiling. No threshold moved. Before launching C, the objection that the discarded rows drive B's distortion was tested over all six B arms and rejected: wMAE's Spearman against the discard rate is -0.03 against +0.83 for hardening, a 12x discard change within seed 0 moved wMAE 0.132 -> 0.146, and `B_default_s0` discards less than `B_model_s0` while retaining fewer exceptions. C then launched on seed 0 only (jobs 43048-43056), labelled EXPLORATORY. A ceiling on C is recorded in §2.15 before its results exist: the lever check passed at mix share 0.4624 against the 0.50 threshold, but pairs on the consequent cannot move a mix term, so at most ~53.8% of B's weighted gap is reachable | The user (decision to run C), Claude Code (checks, run) | §2.15, `results/ar/adult/discard_bias_check.json`, `results/ar/adult/lever_check.md` |
| 2026-10-26 | **`--exploratory` added: Phase 2 may run against a non-GO Gate 2, labelled.** The user asked to run C and see whether it closes B's gap, rather than stop at the gate. The flag turns the §10 refusal into a warning that names the recorded verdict and carries the word EXPLORATORY; `gate2.json` is never edited and no output of such a run is a §11 outcome. What such a run can support is the paired claim "C improves on B" (both tables carry the same parse filter, so it largely cancels); what it cannot support is "C closes >= 50% of B's gap to the floor", which needs B's gap measured precisely. Built and tested (`tests/test_pipelines.py`); **not yet used** -- the user chose to wait for all three seeds' scores first, to check whether the discard biases the rule numbers at all | The user (decision), Claude Code (implementation) | §6 Q16, `assoc/plan.py`, `docs/ar/adult/gate2.md` |
| 2026-10-26 | **S34's batch 64 is split 16 x 4 instead of 32 x 2, and all three seeds' B retrained.** Three `train_B` jobs died at the memory guard on the one crowded device SLURM kept assigning. The effective batch, and so S34, is unchanged. Also a disk cleanup: `runs/` 22 GB -> 4.9 GB, nothing in git or `results/` touched, both B archives kept whole | Claude Code, under the user's "go with A" of 2026-10-26 and Q15's approved mechanism | §2.14 |
| 2026-10-26 | **Q16 answered: add the `", "` junction flag, run both B's.** The user chose to fix B rather than stop at the published code. `--join_with_separator` added to `DPOFeatureAndTarget.py`, default OFF, 11 tests; B retrained on seed 0. Parse failures 0.8005 → 0.0707 (model) and 0.6343 → 0.0465 (default), and the separator probability at the first boundary recovered from 0.142 to 0.940. Gate 2 is still `STOP: precondition failed`: B/model is 0.0707 against the 5% bar. The residual is numeric, not formatting, and concentrated in `capital-loss` and `fnlwgt`. **No threshold was moved and no column dropped**; both would be post-hoc changes | The user (decision), Claude Code (implementation and run) | §2.13, protocol §5.2, `docs/ar/adult/gate2.md` |
| 2026-10-25 | **Cause of B's parse failures measured, and raised as Q16.** The failure is a format collapse: 92% of B/model's 40,130 failures are `missing_columns`, and B's mean probability on the `","` separator at a column boundary is 0.7238 against A's 0.9333, falling to 0.142 at the first boundary, with the next column name taking the mass instead. The mechanism is vanilla quirk #1: the DPO pairs join prompt and completion with nothing between them, so DPO rewards omitting the separator. Nothing was fixed: the quirk is one B keeps (§4.3), and a flag to change it is a protected-file decision for the user (Q16). Recorded only | Claude Code (measurement); Q16 is the user's | §2.12, §6 Q16; probe on the seed-0 A and B models |
| 2026-10-25 | **Adult Phase 1 seed 0 run, and stopped by Gate 2** with `STOP: precondition failed`: B's parse-failure rates are 0.8005 and 0.6343 against the 5% limit (S55). No threshold was touched; the verdict is the protocol working as written (§9.1 forbids interpreting calibration when a precondition fails). Seeds 1 and 2 not run; Phase 2 not reachable without a GO | Claude Code (run), the protocol (verdict) | §2.11, `docs/ar/adult/gate2.md` |
| 2026-10-25 | Four bugs in our own code, found by that run and fixed with tests: B's GPU guard raised to 20 GB after a measured OOM; a sampled row is valid only when its numbers are **finite** (`float("4E2106")` is `inf`, which `pd.to_numeric` refuses); a GPU job whose folder has DONE no longer asks for a GPU (`assoc.plan --mode done`); and `commit_floor` derives the committed summary from every seed on disk, after scoring seed 0 alone dropped the seed-1 and seed-2 rows. None changed a setting, a threshold or a vanilla file | Claude Code | §2.11, commits `80a39e8`, `5f04cb8` |
| 2026-10-24 | **A smoke's lever escalation is reported, not failed.** In `--smoke`, a `lever` job that exits 3 is shown by `assoc.b5_checks` as `ESCALATED (expected, smoke pool)` with its mix share, and is excluded from "every job exited 0"; a real run keeps treating it as a stop that fails both checks. The gate itself is unchanged -- only how a smoke's result is read, because a 300-row pool cannot tell us anything about the method | User (decision), Claude Code (implementation) | §2.10, `assoc/b5_checks.py` |
| 2026-10-24 | **B5's dataset scope is Adult.** diabetes_UCI's and BRFSS's Phase-1 smoke chains were cancelled (jobs 42752-42760, 42763-42771) rather than delay the real Adult runs: neither passes Gate 1 (§2.7, Q13), so neither will ever be run, and a smoke on them proves nothing the Adult chain has not already proven | User | §5 B5, §2.10 |
| 2026-10-24 | The tuning -> C handoff is covered on the CPU (`tests/test_tuning_handoff.py`), the one link a smoke cannot exercise because it passes C its grid point as flags. `SELECTION_KEYS` moved to `assoc/calibrate.py` (where the file is read) and the resolution factored into `calibrate.resolve_grid_point`; writing the test found that C's manifest recorded `grid_point_source` as a bare filename, now the path actually read | User (request), Claude Code | §2.10 |
| 2026-10-13 | **Q14 answered: option (a), the degenerate-perturbation guard.** `--allow_degenerate_perturbation` added to `DPOFeatureAndTarget.py` (protocol §5.2), default OFF so the unflagged file still raises exactly where it raises today; `assoc/vanilla.py` passes it in every B command line and `assoc/train.py` records the counters in the manifest. Fallback: leave that column unperturbed for that pair, **no random draw**, as vanilla's own target-only guards do. Measured firings with the guard: 429 / 206 / 451 per seed, numeric branch only, only `capital-gain` and `capital-loss`. Recorded as a deviation (§4.3), with the reason: the authors' prepared `adult.csv` lacks those columns (`markdowns/main_repo_audit.md:359`), so vanilla never met the case. **No threshold and no setting changed, so `phase1-prereg-adult` stands and was not moved or recreated** | User (decision), Claude Code (implementation) | §4.3, §6 Q14, `tests/test_degenerate_guard.py` |
| 2026-10-13 | Pairs with `chosen == rejected` are now counted per run and split by cause. On Adult: 1,727 / 1,532 / 1,665 of 6,000 pairs per seed, of which **1,340 / 1,348 / 1,257 are vanilla quirk #2** and only 387 / 184 / 408 follow a guard firing. About 22% of B's pairs are therefore degenerate in vanilla itself, which the report states rather than fixes | Claude Code | §4.3 |
| 2026-10-13 | Finding recorded, **not fixed**: audit quirk #3 makes Type II pair selection on Adult effectively position-based, because the correlation matrix's column order is not `df.columns`. Every column is perturbed at roughly the same rate, including the target; the two point-mass columns are hit ~7% of draws each purely by position. B keeps the quirk | Claude Code | §4.5 |
| 2026-10-13 | **Q15 pre-approved conditionally:** if Adult's B runs out of GPU memory, add `--gradient_accumulation_steps` (default unset) and use per-device batch 32 x 2 so S34's effective batch stays 64, logged as a deviation. Adult's B then trained inside memory, so **nothing was added** | User | §6 Q15 |
| 2026-10-12 | **Q15 raised: B runs out of GPU memory at S34's batch 64 on BRFSS's 273-token rows** (job 41329, SMOKE): four forward passes per DPO step with GPT-2's 50,257-wide logits. Measured, not inferred. It blocks only the smoke tests of datasets that Gate 1 already stopped, so it is recorded and left open | Claude Code | §2.10, §6 Q15 |
| 2026-10-12 | The Adult Phase-1 smoke chain was completed to its Gate 2 verdict with **A's model standing in for B**, because B cannot train on Adult (Q14). Those two tables carry the label `SMOKE-stand-in-A-for-B` in their `sample_stats.json`, and `model_dir` in the same file names A's folder, so no reader can mistake them for B. It proves the sampler, the scorer and the Gate 2 evaluator in the chain; it is not a B result and never will be | Claude Code | §2.10 |
| 2026-10-12 | **B5 built (Prompt 6).** The two batch pipelines (`slurm/ar/run_phase1.sh`, `run_phase2.sh`, `pipeline.sh`), twelve job scripts, `assoc/plan.py` (one place for the preflight, the `--time` limits, the §8.2/§10.9 matrix and the run paths), `assoc/b5_checks.py`, `configs/ar/phase2_smoke.yaml` and `docs/ar/RUNBOOK.md`. pytest 496 | Claude Code | §2.10, §5 |
| 2026-10-12 | **Q14 raised: vanilla B crashes on Adult** at `DPOFeatureAndTarget.py:242`, because `capital-gain` and `capital-loss` collapse to one quantile bin on the augmented frame. Every Adult seed, before any training step; measured, not inferred. Nothing was fixed: the file is protected and every route is a binding decision. Phase 1 is blocked until the user chooses | Claude Code | §2.10, §6 Q14 |
| 2026-10-12 | The `--time` limits are **estimates with a margin**, not measurements: one base figure per job type in `assoc/plan.py` (`JOB_MINUTES`) at a reference row length of 150 tokens, scaled by the dataset's S42 `max_length` for the GPU jobs and rounded up to five minutes. Every job prints its wall time and every manifest records `duration_s`, so the first real run tightens them. They are an operational setting, not a protocol setting, which is why they live in code like the §5.3 training constants | Claude Code | §2.10, `assoc/plan.py` |
| 2026-10-12 | A smoke run uses `configs/ar/phase2_smoke.yaml`, which differs from `configs/ar/phase2.yaml` in **four size keys only** (`pool.rows`, `baselines.rows`, `pairs.max_pairs_per_item`, `tuning.sample_rows`); `tests/test_pipelines.py` compares the two key by key, so a smoke can never quietly change a threshold, the loss or the approved S74 grid. A smoke's verdicts are written to `runs/<d>/smoke/docs/`, never to `docs/ar/<d>/` | Claude Code | `configs/ar/phase2_smoke.yaml` |
| 2026-10-12 | Only three jobs may soften an exit code, and only in a smoke test: `gate2`, `gonogo` and `tune`, through `ar_run <artifact>`. In a smoke the protocol's sizes cannot hold (a table has 200 rows, never 10,000), so a size-dependent outcome is the expected plumbing result and the chain continues if the report was written. A real run always passes `-`, so its exit code is never softened, and the verdict is always read from the artifact | Claude Code | `slurm/ar/common.sh`, `tests/test_pipelines.py` |
| 2026-10-12 | `assoc/utility.py` builds the §7.3 preprocessing only when a model will be fitted, so a table with no usable row returns NaN metrics with a flag instead of raising inside `StandardScaler`. §7.3 already prescribes "NaN plus a flag" for a single-class table; a table with no row is the same degenerate case. No metric value changed | Claude Code | §2.10 |
| 2026-10-12 | Job logs live in `runs/<d>/logs/phase<n>/`, not inside the folder an entry point writes: `assoc/runs.py` deletes an unfinished folder before a retry, which would take an open SLURM log file with it | Claude Code | §4.4 |
| 2026-10-12 | **B4 built (Prompt 5).** The lever check (§10.1), D1-D3 with the §7.5 efficiency metrics (`assoc/posthoc.py`), `assoc/calibrate.py` (the port of `reference/ar/retabsyn_calibration.py`, with all four required C checks passing), the §10.7 tuning runner and selection rule, and the §11 go/no-go evaluator. `configs/ar/phase2.yaml` added. pytest 418 | Claude Code | §2.9, §5 |
| 2026-10-12 | **The C tuning grid (S74) is approved and fixed: learning rate {1e-6, 1e-5, 1e-4} × epochs {1, 3} × batch size {16}, 6 points, seed 0 only.** Claude Code proposed three options with the cost of each; the user chose the 6-point learning-rate sweep. Batch 16 was fixed because Adult's pair count (about 900-1,400) gives roughly 90 optimiser steps per epoch there, where 64 would give about 22. The grid now serves every dataset unchanged | User | `configs/ar/phase2.yaml`, `tests/test_tune.py` |
| 2026-10-12 | **Reading of §11's seed quantifiers, recorded before any result.** §11 writes "in every seed" on conditions (1), (2) and the held-out half of (5); the other conditions carry no quantifier, so the evaluator reads them on the **mean over seeds** and reports the per-seed values next to them. This is an implementation reading of the text the user already confirmed in Q4, not a new threshold; it is listed in every `gonogo.json` under `settled_questions.seed_quantifiers` and in `docs/ar/<d>/phase2.md`. Flagged to the user in the Prompt 5 report | Claude Code | `assoc/gonogo.py` (`PER_SEED_CONDITIONS`), §2.9 |
| 2026-10-12 | Threshold comparisons in the go/no-go and in the tuning guard carry a 1e-9 tolerance, because they compare a **mean over seeds** against a threshold and the mean of three identical floats is not exactly that float (numpy gives 0.8000000000000002 for three 0.8s). Values within the tolerance count as equal, and §11's own inequality then decides: "at least" and "at most" include the boundary, "below" and "above" exclude it. No threshold moved | Claude Code | `assoc/gonogo.py` (`EPS`), `assoc/tune.py` (`GUARD_EPS`) |
| 2026-10-12 | The Phase-2 settings live in `configs/ar/phase2.yaml` (pool and table sizes, the lever-check thresholds, S71's pair settings, S76's noise gate, S72's loss and the S74 grid), validated key by key like `rules.yaml`. The §11 go/no-go thresholds stay as named constants in `assoc/gonogo.py`, exactly as Gate 2's live in `assoc/gate2.py`: they are preregistered decision thresholds, not procedure settings | Claude Code | `configs/ar/phase2.yaml`, `assoc/config.py` |
| 2026-10-12 | D1, D2 and D3 record the **pool's** parse-failure rate in their `sample_stats.json`, and the go/no-go's precondition reads it there. Their rows are the pool's rows: no text was generated for them, so the pool's sampling diagnostics are the ones that describe them. Each folder also carries `efficiency.json` (§7.5) and the pool's `order.csv` rows, so the §7.6 order diagnostics keep working | Claude Code | `assoc/posthoc.py`, `assoc/gonogo.py` |
| 2026-10-12 | The lever check weights each rule's gap by its **training-side** region share and takes the truth from the 1,000-row target t_k, because the test split may not be read outside `assoc/score.py`. Its escalation share has every target rule in the denominator, including the rules with no lever column ("no Z"), so a handful of "mix" rules cannot escalate Phase 2 on their own | Claude Code | `assoc/lever_check.py`, §2.9 |
| 2026-10-12 | C's training is refused unless a grid point is given: either the seed-0 tuning selection (`results/ar/<d>/phase2/tuning_selection.json`) or explicit flags for a smoke test. There is no default learning rate, epoch count or batch size for C, so no run can silently use an untuned setting | Claude Code | `assoc/calibrate.py` |
| 2026-10-12 | The 480 MB checkpoint the B4 GPU check overfit was deleted after the check (S82: `runs/` stays small on the 200 GB home volume). `runs/env_check/b4_checks.json` keeps every number, including the per-pair log-ratios before and after | Claude Code | §2.9 |
| 2026-10-12 | **B3 built (Prompt 4).** The protocol §5.2 flags added to the two vanilla scripts and nothing else; the augmented-frame hash helper; `assoc/sample.py` (protocol §6), `assoc/score.py` (§7.1–§7.6, all three target types), `assoc/gate2.py` (§9) and the A/B training wrapper; floors and real-data references for every CONFIRMED dataset; the Adult seed-0 floor and test-side counts exact against §2.1; both GPU checks passed; pytest 304 | Claude Code | §2.8, §5 |
| 2026-10-12 | `assoc/runs.py` now writes strict JSON: a non-finite metric is written as `null`, not `NaN`, in every `manifest.json` and committed result file. An undefined metric (an empty rule group, a median over no rows) is a real outcome and must stay machine-readable; `NaN` is not JSON and other tools refuse it. No metric value changed | Claude Code | `results/ar/<d>/phase1/floor_and_real/` |
| 2026-10-12 | The §5.3 training settings (S32–S37) live as named constants in `assoc/train.py` rather than in a new `configs/ar/phase1.yaml`. The protocol's layout lists that file, but nothing in B3 needs to vary those values, and inventing a config schema now could clash with the batch pipelines of B5. If B5 needs one, it lifts the constants | Claude Code | `protocol.md` §2.1, §5.3 |
| 2026-10-12 | The CatBoost training log folder (`catboost_info/`, written into the working directory by the utility models) is git-ignored. The §7.3 constructors are left exactly as the protocol spells them, so the folder is ignored rather than suppressed with an extra argument | Claude Code | `.gitignore` |
| Before 2026-10-11 | DPO for functional dependencies abandoned as the main direction | User + Claude (web) | §3 |
| Before 2026-10-11 | Direction: calibrated preservation of soft association-rule structure. The transaction view is for mining and scoring only; the generator is unchanged | User | `research_spec.md` §1–3 |
| Before 2026-10-11 | Design: Adult, N = 1,000, 500/500 mining/validation, untouched test split, 3 seeds; FP-growth (support 0.02, LHS ≤ 2, non-label RHS); Fisher + Holm validation; 10,000 rows per table | User | S04–S07, S20–S23, S44 |
| Before 2026-10-11 | Calibration, not enforcement. Residual soft labels chosen over frequency-matched pairs (TOY evidence). Two-stage C with a frozen-B reference | User + Claude (web) | S70–S73 |
| Before 2026-10-11 | Baselines must include post-hoc filtering, raking and rejection (D1–D3). Do not assume DPO is better | User | §10, §11 |
| Before 2026-10-11 | Gates, thresholds and the go/no-go criteria. They are proposed heuristics, fixed before results | Claude (web), accepted by the user | §9, §11 |
| 2026-10-11 | Start from scratch on `exp/ar-mining`; the FD work is out of scope | User | Audit §5 |
| 2026-10-11 | Post-audit recommendations adopted as DEFAULT, pending confirmation: S01, S02, S08, S30–S38, S40, S42, S43, S45, S52 preprocessing, S53–S55, S80–S82 | Claude (web) | Q1 |
| 2026-10-11 | Q2–Q5 raised at handoff | Claude (web) | §6 |
| 2026-10-11 | Handoff to Claude Code | User | This file |
| 2026-10-11 | The code must be general to all datasets. Everything dataset-specific lives in dataset cards (S09); Adult is the reference dataset and runs first; the other datasets on disk are in scope, one at a time | User | `protocol.md` §13, `datasets.md` |
| 2026-10-11 | Generality rules adopted as DEFAULT, pending confirmation: S14–S17, S46, S56–S58, S62 | Claude (web) | Q1 |
| 2026-10-11 | Build everything first, then run the experiments as SLURM batches. Prompts 1–6 implement and smoke-test the whole pipeline, including the Phase-2 code, for every chosen dataset; the user launches full runs from `docs/ar/RUNBOOK.md`; Phase 2 still runs only after a GO. S74–S77 are therefore decided before any result | User | `roadmap.md`, `prompts.md` |
| 2026-10-11 | **Prompt 1 (B0) intake verified.** Branch `exp/ar-mining`, `main` at `59f4898`, clean tree, no `assoc/` code, handoff committed (`7994d5f`). All 7 `reference/ar/` sha256 values match §2.5 and `adult.zip` matches S02 (`sha256sum`). No vanilla `.py` file differs from `main` | Claude Code | §1, §2.5 |
| 2026-10-11 | **Q1: all 33 DEFAULT settings CONFIRMED as recommended, with no override** — S01, S02, S08, S14–S17, S30–S38, S40, S42, S43, S45, S46, S52 (preprocessing), S53, S54 (Shape and Corr), S55–S58, S61 (the † readings), S62, S80–S82. They are now binding like DECIDED settings | User | `protocol.md` §1 |
| 2026-10-11 | **Adult card values confirmed** (`datasets.md` §1 YAML: source, columns, types, binary target with positive class `>50K`, no drops, `transaction_exclude` = `fnlwgt` + `education-num`, no `text_codes`, split 0.2/42/1000, the `expected` counts). The card file `configs/ar/datasets/adult.yaml` is written with `status: CONFIRMED` in Prompt 2 | User | `datasets.md` §1, §2.1 |
| 2026-10-11 | **Q2: exaggeration is measured relative to the floor** (model − floor) in Gate 2 condition (b) and in the "STOP: no problem" row, because the floor's own +0.012 is selection bias, not a model defect. A training-row copy can no longer trigger GO on (b) | User | `protocol.md` §9.2; S60 |
| 2026-10-11 | **Q3: Gate 2 condition (c) applies in every seed**, matching (a) and (b) | User | `protocol.md` §9.2 |
| 2026-10-11 | **Q4: the go/no-go operational readings stand as written in §11** (privacy: exact-copy share ≤ B + 0.01 and median DCR ≥ 0.95 × B; beats D2/D3 on cost or on held-out rules, with the stated thresholds) | User | `protocol.md` §11; S61 |
| 2026-10-11 | **Q5: the parse-failure precondition is 5%** per evaluation table | User | S55; `protocol.md` §9.1 |
| 2026-10-11 | **S74 (Q6): Claude Code proposes the C tuning grid in Prompt 5, the user approves it once, and that one grid serves every dataset**, written to `configs/ar/phase2.yaml`. Selection and the utility guard stay as in §10.7 | User | S74; `protocol.md` §10.7 |
| 2026-10-11 | **S75 (Q7): one round only.** Measure, build pairs, train, re-measure, stop. No second round and no threshold to compute | User | S75; `protocol.md` §10.7 |
| 2026-10-11 | **S76 (Q7): the Wilson-interval noise gate is adopted.** C skips a target rule whose confidence on B's pool lies inside that rule's Wilson 95% interval (S24); skipped rules are recorded | User | S76; `protocol.md` §10.7 |
| 2026-10-11 | **S77 (Q7): no E.** Extra SFT is dropped from the run matrix. Adding it later would be a new decision | User | S77; `protocol.md` §10.8, §10.9 |
| 2026-10-11 | **Q10: datasets for this build are `adult` (reference), `diabetes_UCI` and `BRFSS` (study), with `wilt` as a pipeline check only.** business_licenses and university stay optional for Prompt 7 (BD). Their card decisions come in Prompt 3 with profiler evidence (Q11) | User | `datasets.md` §3; `roadmap.md` B2 |
| 2026-10-11 | Protocol §6 step 1 made exact: the augmented frame's `integer_columns` is every `int64/int32/int16/int8` column, as both vanilla scripts build it (`pretrain.py:88-92`, `DPOFeatureAndTarget.py:366-369`); passing `None` rounds nothing (`smote.py:41-42`, whose docstring claims otherwise). Wording only, so the port reproduces vanilla exactly | Claude Code | Prompt 1 report (b) |
| 2026-10-12 | **Q13 answered: option (a).** The Gate 1 results are accepted as recorded. diabetes_UCI (9/13/14) and BRFSS (12/24/28, seed 0 below 20) are **not runnable at N = 1,000** and will be reported as findings in the report, not re-tuned: no Gate 1 threshold change and no `n_train` change for any dataset. Phase 1 proceeds with **adult only**; another dataset may be added later through Prompt 7 (roadmap BD), which would be its own decision. This keeps the preregistration honest: the threshold was fixed before the results and nothing moved after them | User | §2.7, §5, §6 Q13 |
| 2026-10-12 | **Prompt 3 card decisions (Q11), all 13 as recommended by Claude Code, answered in one message by the user.** diabetes_UCI: (1) keep the 3 target classes, order NO, >30, <30; (2) `time_in_hospital` and `num_procedures` stay **numeric**, overriding S15's draft proposal of categorical (14 and 7 distinct values), because they are genuine counts and S15's rule is only a card-drafting aid (§13 G3); (3) `transaction_exclude` = `change` + `diabetesMed` (determined at 0.9984 and 0.9996); (4) the 13 near-constant drug columns are left to S14, no card change; (5) `gender` keeps "Unknown/Invalid" (3 of 101,101 rows). BRFSS: (6) binary target, 1 versus {3, 4}, dropping 2 and 7; (7) classes named **"Yes"/"No"** (capitalised, so they cannot collide with ordinary lowercase English in the G1 literal scan); (8) **88 → 0 and 77 → NA** in `PHYSHLTH` and `MENTHLTH` (option c), which drops 8,503 rows; (9) `text_codes` for the 17 coded categorical columns; (10) the derived groups as proposed, 13 transaction columns; (11) the "don't know" codes inside the kept categorical columns stay as values; (12) `WEIGHT2` and `HEIGHT3` stay in the generator table (`drop_columns: []`). wilt: (13) stays DRAFT, pipeline check only | User | §2.7, `configs/ar/datasets/{diabetes_UCI,BRFSS}.yaml`, `results/ar/<d>/profile.md` |
| 2026-10-12 | Decision 8 is a row-level override, so BRFSS Part B was re-run on the CONFIRMED card (§13 G5). **No column-level recommendation changed:** the same 47 flags, the same 18 dependency pairs, the same 12 determination flags, no near-constant column, no leakage flag, the same type proposals, SMOTE still 0.000 everywhere with text codes. Only third-decimal drift from the 8,503 dropped rows, plus `WTKG3`'s determination R² 0.9991 → 1.0000 (already flagged) | Claude Code | `results/ar/BRFSS/profile.json` |
| 2026-10-12 | **Gate 1 recorded per dataset (S29, §13 G9), threshold unchanged.** adult PASS (103/105/102); diabetes_UCI FAIL at every seed (9/13/14); BRFSS FAIL at seed 0 (12), PASS at seeds 1 and 2 (24, 28). Both study datasets are therefore marked **not runnable** and stopped, and no threshold was changed for any dataset. Raised as Q13 for the user | Claude Code | §2.7, §5, §6 Q13 |
| 2026-10-12 | **B2 built (Prompt 3).** The reference rule pipeline ported into dataset-agnostic `assoc/` modules with `configs/ar/rules.yaml`; the §4.8 regression and every §2.1 seed-0 check exact for Adult seeds 0–2; function-by-function equivalence with `reference/ar/assoc_audit.py` in the test suite; the profiler reproduces its Adult REFERENCE output; the wilt DRAFT card smoked end to end; 171 tests passing | Claude Code | §2.7, §5 |
| 2026-10-12 | Two accidental G1 literal collisions with BRFSS's class names were reworded rather than allow-listed: `'yes'` in `assoc/profile.py` (a table cell, now "trivial") and the word "no" in a comment in `slurm/ar/env_check.sbatch`. The scan's allow-list is still empty | Claude Code | `tests/test_g1_generality.py` |
| 2026-10-12 | The profiler collapses dependency flags whose right-hand column is near-constant into one summary line (diabetes_UCI produced 429 such flags, and every one of its flags was of that kind). Presentation only: the complete list stays in `profile.json`, and no threshold changed | Claude Code | `assoc/profile.py` |
| 2026-10-12 | **Q12 settled: the miner is `mlxtend==0.23.4`** (S20, S80 updated). The user confirmed 0.24.0, but 0.24.0 requires scipy >= 1.16.3, which has no Python 3.10 build, so it is uninstallable here too; 0.23.4 is the newest that resolves against the pinned stack and it moved no other package. Accepted because `fpgrowth` is algorithmically unchanged through 0.25.0, the code never calls `association_rules`, and the §4.8 counts reproduce exactly for seeds 0–2 (§2.6) | User + Claude Code | §6 Q12, §2.6 |
| 2026-10-12 | Correction to the Prompt 2 report: the earlier recommendation of 0.24.0 was wrong. It checked 0.24.0's Python requirement but not its transitive `scipy >= 1.16.3` requirement, which also rules it out on Python 3.10 | Claude Code | §6 Q12 |
| 2026-10-11 | **B1 built (Prompt 2).** `retabsyn_ar` cloned and locked; `slurm/ar/common.sh`; `assoc/` run, card and data modules; Adult card CONFIRMED on disk; Adult data for seeds 0–2 with the §3.3 counts exact; G1 scan and 75 tests passing; env-check job 41144 passed | Claude Code | §5, §4.2 |
| 2026-10-11 | **Q12 raised: `mlxtend==0.25.0` (S80, S20) cannot be installed on Python 3.10.21** (it requires >= 3.11); 0.24.0 is the newest available. Not substituted, because S80 and S20 are CONFIRMED. The miner is therefore not installed and B2 cannot start until this is answered | Claude Code | §6 Q12 |
| 2026-10-11 | Cluster facts found while making the env check pass, all recorded as hazards: SLURM's spool copy breaks `${BASH_SOURCE[0]}`; the compute node resolves neither the conda env by name nor `$HOME/.cache` (only the `/u/...` spelling of home carries `.cache`), so `common.sh` activates by prefix and exports `HF_HOME`; the site `sbatch` rejects `--wrap` | Claude Code | §4.4 |
| 2026-10-11 | The env check's loss check was widened to accept `train_loss`: a run short enough to miss `logging_steps=10` reports no per-step `loss`, which failed job 41143 although both scripts exited 0. Checker bug, not an environment fault | Claude Code | `assoc/env_check.py` |
| 2026-10-11 | Protocol §6 step 1 made exact about `integer_columns`; `datasets.md` §1 now states that `target_classes` drops any value it does not list and that a multiclass card's class order comes from that map (protocol §7.3). Documentation of existing fields, no new field | Claude Code | Prompt 1 report (b), B1 |
| 2026-10-11 | Audit filename corrected in the docs: the file on disk is `markdowns/main_repo_audit.md`, not the `retabsyn_repo_audit.md` name the handoff used. References fixed in `CLAUDE.md`, `status.md` §2.4 and `datasets.md`. Documentation only; no effect on the research design | Claude Code | Prompt 1 report (b) |
