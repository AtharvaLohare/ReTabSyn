# Experiment protocol: association-rule calibration on ReTabSyn

This file says exactly what to run and how. §1 is the single source of truth for settings.
- Background and the research rationale: `research_spec.md`.
- Evidence and the decision log: `status.md`.
- Datasets: the procedures are the same for every dataset. Where §1–§12 name Adult's columns, files or counts, those are the Adult card's values; other datasets take them from their own cards. §13 gives the generic rules, and `datasets.md` gives the card format and each dataset's facts and open decisions.
- Paths use `<d>` for the dataset name (Adult: `adult`).

## 0. Status labels

**Settings:**
- **DECIDED** — fixed in the research conversation.
- **DEFAULT** — recommended after the repository audit and adopted unless the user overrides it in Prompt 1.
- **CONFIRMED** — a DEFAULT the user has confirmed.
- **NOT SPECIFIED** — to be decided with the user when it is reached.

**Results:** ACTUAL, REFERENCE, TOY, STAND-IN, SMOKE, PLANNED, NOT RUN (see `CLAUDE.md`).

## 1. Settings (single source of truth)

Change a setting only with the user's approval, and record the change in `status.md` §7.

### Data

S01–S08 and S10 are written with the Adult card's values. For every other dataset, the same settings take their values from that dataset's card (S09, §13), and the procedures stay the same.

| ID | Setting | Value | Status |
|---|---|---|---|
| S01 | Reference dataset | UCI Adult, all 15 columns in UCI order (`age` first, `income` last). It runs first, and its REFERENCE checks (§4.8, `status.md` §2.1) prove the generic code | CONFIRMED |
| S02 | Raw source | `datasets/adult/data/adult.zip` (sha256 `7537312dd56c2b98035880805ce99e68183a30ee468aa5329d6df0fbb3cc21bb`): `adult.data`, then `adult.test` | CONFIRMED |
| S03 | Cleaning | Skip `adult.test`'s first line (`\|1x3 Cross validator`). Strip whitespace around values. Strip the trailing "." from `adult.test` labels. Drop every row containing "?" | DECIDED |
| S04 | Test split | `train_test_split(clean, test_size=0.2, random_state=42)` on the 45,222 clean rows (not stratified). Identical for all seeds | DECIDED |
| S05 | Training rows | `pool.sample(n=1000, random_state=s).reset_index(drop=True)`; n is the card's `split.n_train`. The extra arm `adult_n6000` draws 6,000 rows (3,000 mining + 3,000 validation in S06), beside `adult`, which stays at 1,000 (user, 2026-11-02; `status.md` §7) | DECIDED (extra arm added, user, 2026-11-02) |
| S06 | Mining / validation | `mine, val = train_test_split(train, test_size=0.5, random_state=s)`. The first output is mining (500 rows), the second is validation (500 rows) | DECIDED |
| S07 | Seeds | s ∈ {0, 1, 2} | DECIDED |
| S08 | Generator input | Per seed, a CSV of the 1,000 training rows with `SOURCE_LABEL="train"` and no test rows. Test rows go in a separate file | CONFIRMED |
| S09 | Dataset cards | Every dataset-specific value lives in `configs/ar/datasets/<d>.yaml` (fields in `datasets.md` §1). The code reads nothing dataset-specific from anywhere else, and supports binary, multiclass and regression targets (§13) | DECIDED (user, 2026-10-11) |

### Transaction view and rules

| ID | Setting | Value | Status |
|---|---|---|---|
| S10 | Columns excluded from the transaction view | Adult: `fnlwgt`, `education-num` (card field `transaction_exclude`) | DECIDED |
| S11 | Numeric bins | See §4.1. Fitted on the 1,000 training rows, then frozen | DECIDED |
| S12 | Item labels | See §4.1 | DECIDED |
| S13 | Unseen values | Excluded from scoring and counted | DECIDED |
| S14 | Near-constant columns | A column whose most frequent value covers ≥ 99% of the 1,000 training rows is left out of the transaction view for that seed and listed in `bins.json`. No Adult column qualifies (REFERENCE: highest share 0.963), so Adult is unaffected | CONFIRMED |
| S15 | Column types | A CONFIRMED card lists every column as numeric or categorical; the code never infers types at run time. To draft a card, the profiler proposes numeric for a numeric-dtype column with more than 15 distinct values in the pool, and categorical otherwise (REFERENCE: this gives Adult's 6 numeric columns) | CONFIRMED |
| S16 | Profiler | `assoc/profile.py` (§13 G5): flags for drafting a card. It decides nothing by itself | CONFIRMED |
| S17 | Value representation | Numeric columns whose values are all whole numbers are stored as integers (as Adult's are). Categorical columns listed in the card's `text_codes` are stored as text codes (§13 G2). Everything else is stored as in the cleaned source. No effect on Adult | CONFIRMED |
| S20 | Miner | FP-growth (`mlxtend.frequent_patterns.fpgrowth`), **mlxtend 0.23.4** — the newest release installable on this Python 3.10 environment (0.25.0 needs Python ≥ 3.11; 0.24.0 needs scipy ≥ 1.16.3, which has no 3.10 build). Equivalent for this protocol: `fpgrowth` is algorithmically unchanged through 0.25.0 (0.25.0 only added `min_support` validation, and our 0.02 is inside the valid interval), the code never calls `association_rules`, and the §4.8 regression reproduces exactly on all three seeds (verified 2026-10-12). Itemsets of at most 3 items (so LHS ≤ 2). Minimum support 0.02 on the mining half | DECIDED (version revised, user, 2026-10-12) |
| S21 | Rule shape | RHS is one item whose column is not the target (Adult: `income`). The target may appear in the LHS. LHS and RHS columns differ | DECIDED |
| S22 | Mining filters (mining half) | See §4.2 | DECIDED |
| S23 | Validation | One-sided Fisher exact test (`alternative="greater"`) on the validation half. Holm correction over all candidates, α = 0.05 | DECIDED |
| S24 | Targets | Confidence on all 1,000 training rows. Record the Wilson 95% interval. Frozen | DECIDED |
| S25 | Hard / soft | Target ≥ 0.98 means hard; otherwise soft | DECIDED |
| S26 | Duplicate removal (soft rules) | See §4.4 | DECIDED |
| S27 | Target / held-out split | See §4.4 | DECIDED |
| S28 | Forbidden pairs | See §4.5 | DECIDED |
| S29 | Gate 1 | At least 20 validated soft rules (before duplicate removal) with a target in [0.6, 0.97] | DECIDED |

### Models A and B

| ID | Setting | Value | Status |
|---|---|---|---|
| S30 | Vanilla | `main` at `59f4898` as is, quirks included (`status.md` §4.3) | CONFIRMED |
| S31 | Backbone | `gpt2` (already cached) | CONFIRMED |
| S32 | Model A (GReaT) | `pretrain.py`: 50 epochs, batch 64, fp16 as coded, `--shuffle_data`, `--split_label`, `--efficient_finetuning ""` | CONFIRMED |
| S33 | SMOTE | `--N_aug -114514` in both scripts (5,000 rows at N = 1,000; the paper's M(N) = 5). `--test_idx s`. A card may set `split.n_aug` instead (absent = -114514); `adult_n6000` sets 0, no SMOTE rows, which vanilla supports with no code change (user, 2026-11-02) | CONFIRMED (extra arm added, user, 2026-11-02) |
| S34 | Model B (ReTabSyn DPO) | `DPOFeatureAndTarget.py`: β 0.1, λ_reg 0.1, 3 epochs, learning rate 1e-4, per-device batch 64, `--perturb_target_prob 0.5`, `--shuffle 1`, `--dpo_data 0`, `--max_seq_len 512` (required but unused). Every other argument at its default | CONFIRMED |
| S35 | Training seed | `--seed s` for A and B | CONFIRMED |
| S36 | DPO checkpoints | `--save_strategy no`. The final model is still saved | CONFIRMED |
| S37 | DPO pair train/eval split | `--pair_split_seed s` | CONFIRMED |
| S38 | Optional B_lib | B with the learning rate and batch size left unset (library values 1e-6 and 8). Seed 0, model setting only. Informational; not used by any gate | CONFIRMED (optional) |

### Sampling

| ID | Setting | Value | Status |
|---|---|---|---|
| S40 | Sampling settings | **model**: temperature 1.0, `top_k` 0 (off), `top_p` 1.0. **default**: temperature 0.7, `top_k` 50, `top_p` 1.0 (the vanilla sampler) | CONFIRMED |
| S41 | Start column | First column of the card's order (Adult: `age`). Start values drawn from the SMOTE-augmented training frame, exactly as vanilla does | DECIDED |
| S42 | `max_length` | ceil(1.3 × the largest GPT-2 token count over the serialized augmented training rows) | CONFIRMED |
| S43 | Generation batch | 100 sequences per `generate` call | CONFIRMED |
| S44 | Sample sizes | 10,000 parsed rows per evaluation table. 30,000 per pool | DECIDED |
| S45 | Sampling seed | A fixed integer per (seed, model, setting), recorded in the manifest | CONFIRMED |
| S46 | Context limit | If S42's `max_length` exceeds 1,024 tokens (GPT-2's context), stop before any GPU job and ask | CONFIRMED |

### Metrics and gates

| ID | Setting | Value | Status |
|---|---|---|---|
| S50 | Association metrics | §7.1, computed separately for target, held-out and hard rules | DECIDED |
| S51 | Retention window and hardening threshold | Window: 0.70 ≤ c ≤ 0.97. Hardening threshold: 0.99 | DECIDED |
| S52 | Utility, binary targets (Adult) | Classifiers DECIDED: logistic regression, Gaussian NB, decision tree, random forest, XGBoost, CatBoost. Each is trained on a synthetic table and tested on the test split; report AUROC. ECE and Brier for logistic regression and XGBoost. The preprocessing and settings in §7.3 are CONFIRMED (user, 2026-10-11) | DECIDED / CONFIRMED |
| S53 | Privacy | DCR and exact-copy share (§7.4) | CONFIRMED |
| S54 | Fidelity | Shape and Corr (§7.7), implemented in-house, after the Gate 2 essentials. α-precision/β-recall and MIA: still NOT SPECIFIED (Q8, due in Prompt 8) | CONFIRMED / NOT SPECIFIED |
| S55 | Parse-failure precondition | Each evaluation table must have a parse-failure rate below 5% before gating | CONFIRMED |
| S56 | Utility, multiclass targets | The same six classifiers; macro one-vs-rest AUROC; top-label ECE (15 bins) and multiclass Brier for logistic regression and XGBoost (§7.3) | CONFIRMED |
| S57 | Utility, regression targets | Linear regression, decision tree, random forest, XGBoost and CatBoost regressors; R² and RMSE (§7.3) | CONFIRMED |
| S58 | Primary utility | Mean AUROC (binary), mean macro AUROC (multiclass) or mean R² (regression) over the models. Every utility rule in §9–§11 uses it, with the tolerances written there | CONFIRMED |
| S60 | Gate 2 | §9. Exaggeration is measured relative to the floor, and condition (c) applies in every seed (Q2 and Q3, settled by the user on 2026-10-11) | DECIDED |
| S61 | Go / no-go | §11. The operational readings marked there are CONFIRMED as written (Q4, user, 2026-10-11) | DECIDED / CONFIRMED |
| S62 | Gates per dataset | Gate 1, the Gate 2 preconditions, Gate 2 and the go/no-go are applied to each dataset separately, with the same thresholds and the same Q2–Q5 answers. A dataset that fails Gate 1 is reported and stopped; thresholds are never changed for a dataset | CONFIRMED |

### Phase 2 (method C)

| ID | Setting | Value | Status |
|---|---|---|---|
| S70 | C structure | Two-stage: start from B; frozen B is the reference | DECIDED |
| S71 | C: λ and pairs | **Joint mode (the method since 2026-10-28, user; `status.md` §2.19-§2.24):** rake B's 30,000-row model-setting pool on every target rule (at most 200 sweeps, tolerance 1e-4), exactly as D3 does; draw 12,000 pairs of two pool rows sharing the start column's value (the sampler's start prompt); the row with the larger raking weight is chosen; λ = \|log w_i − log w_j\| clipped to 3, pairs with λ < 0.05 skipped; q = sigmoid(β λ). **Single mode (the original C, §2.18, kept to reproduce its runs):** λ from raking on the noise-gated target rules; per-row sum; clip to ±3; skip \|λ\| < 0.05; at most 400 pairs per consequent item; real rows only. **C variants (user, 2026-11-02):** `pairs.top_k` keeps only the k target rules with the largest leverage, supp(A u b) - supp(A) supp(b), on the training rows, and rakes those; `null` = every target rule (C). `C_top20` = C with `configs/ar/phase2_top20.yaml` (k = 20), trained from the same B in its own folder and scored on every rule, exactly as C | DECIDED (joint mode: user, 2026-10-28; C_top20 variant: user, 2026-11-02) |
| S72 | C: loss | Soft-label DPO plus the DPO-Positive penalty. β 1.0, λ_reg 0.1 | DECIDED |
| S73 | C: serialization | Prompt ends with ","; completion is " col is value" (joint mode: the prompt is "<first column> is <value>," and the completion is the rest of the row in the card's column order) | DECIDED |
| S74 | C: learning rate, epochs, batch | A small grid on seed 0, selected on training-side targets only (§10.7). Claude Code proposes the grid in Prompt 5; the user approves it once; the same grid then serves every dataset and is written to `configs/ar/phase2.yaml`. For joint mode (user, 2026-10-28): learning rate {1e-5, 3e-5} × epochs {1, 3} × batch {16}, with a sampling guard: a point that cannot give its 10,000 rows within 3× as many sequences is recorded short and never selected `adult_n6000` runs no grid: its C and C_top20 reuse `adult`'s selected point (`results/ar/adult/phase2/tuning_selection.json`, lr 3e-5, 1 epoch, batch 16; user, 2026-11-02) | CONFIRMED |
| S75 | C: second-round threshold | One round only: measure, build pairs, train, re-measure, then stop. No second round, and no threshold to compute | CONFIRMED |
| S76 | C: noise gate | Single mode only. Skip a target rule whose current confidence on B's pool lies inside that rule's Wilson 95% interval (S24), so C does not chase sampling noise in the 1,000 rows. Record every skipped rule. Joint mode rakes every target rule, as D3 does | CONFIRMED |
| S77 | E (extra SFT) | No E. It is not in the run matrix (§10.9); adding it later would be a new decision | CONFIRMED |

### Environment

| ID | Setting | Value | Status |
|---|---|---|---|
| S80 | Environment | Clone `retabsyn` into `retabsyn_ar`. Add `mlxtend==0.23.4` (see S20; 0.25.0 and 0.24.0 cannot be installed on Python 3.10.21), `statsmodels` and `pytest`, and nothing else; install under `env/constraints_before.txt`, which pins every pre-existing package so the additions cannot move the core stack. Lock to `env/requirements.lock.txt`. Fallback if the env check fails inside TRL or datasets: rebuild from `environment.x86_64.yml` plus the same three packages, then re-check | CONFIRMED (mlxtend version revised, user, 2026-10-12) |
| S81 | Offline mode | `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` in every job (gpt2 is already cached under `~/.cache/huggingface`) | CONFIRMED |
| S82 | Disk | `runs/` lives on the home NFS volume (200 GB in total). DPO checkpoints off | CONFIRMED |

## 2. Layout and run conventions

### 2.1 Repository layout (new files only)

```
assoc/            package: data prep, profile, itemize, rules, metrics, baselines, sample, score, utility, runs
                  (dataset-agnostic: no dataset names, columns, values or counts)
configs/ar/       rules.yaml, phase1.yaml, phase2.yaml (shared by all datasets)
configs/ar/datasets/<d>.yaml   one card per dataset (datasets.md §1)
slurm/ar/         common.sh, env_check.sbatch, train_A.sbatch, train_B.sbatch, sample.sbatch,
                  score.sbatch, submit_phase1.sh --dataset <d> (Phase 2 scripts added later)
tests/            pytest
results/ar/<d>/   committed small outputs per dataset (data_manifest.json, profile.*, rules/, phase1/,
                  phase2/, figures/)
results/ar/figures/   cross-dataset figures (report only)
docs/ar/          handoff docs and report.md; per dataset docs/ar/<d>/gate2.md and phase2.md
env/              requirements.lock.txt, freeze diffs, env-check output
runs/             git-ignored: data, checkpoints, samples, pools, logs
```

### 2.2 Run folders

```
runs/env_check/                               tiny vanilla A and B run (Adult, seed-0 rows)
runs/<d>/data/                                clean.csv, test.csv, s{s}/<d>_n1000_s{s}.csv, s{s}/mine_idx.json, s{s}/val_idx.json
runs/<d>/smoke/                               smoke tests (not results)
runs/<d>/phase1/s{s}/A/                       pretrain.py outputs for seed s
runs/<d>/phase1/s{s}/B/                       DPOFeatureAndTarget.py outputs for seed s
runs/<d>/phase1/s{s}/samples/{A|B}_{model|default}/   samples.csv, order.csv, sample_stats.json
runs/<d>/phase1/s0/samples/Blib_model/        optional (S38)
runs/<d>/phase1/scores/                       per-table metric files
runs/<d>/phase2/s{s}/{pool,D1,D2,D3,C}/       Phase 2 (no E: S77)
```

### 2.3 Manifest fields

Every entry point writes a `manifest.json` with these fields:
- dataset name, and the sha256 of its card;
- git commit hash and dirty flag;
- full command line;
- resolved config;
- sha256 of each input file;
- sha256 of `env/requirements.lock.txt`;
- Python, torch, transformers, trl and be_great versions;
- SLURM job id and array index, node, GPU name;
- seeds used;
- start and end time;
- output file list with row counts.

`DONE` is written after the manifest.

### 2.4 Seeds

Seed s fixes:
- the 1,000-row subset and the 500/500 split (S05, S06);
- SMOTE, through `--test_idx s`;
- the training seed (S35);
- the DPO pair split (S37);
- the target/held-out column shuffle (S27).

Sampling seeds follow S45. Every script also seeds Python `random`, NumPy and torch explicitly.

## 3. Data preparation (Adult card)

This section is the Adult instance of the generic loader (§13 G2). Other datasets run the same code with their own card; their expected counts are the card's `expected` values.

### 3.1 Steps
1. Open `adult.zip` and check its sha256 (S02).
2. Read `adult.data`, then `adult.test`. Use the 15 UCI column names: `age, workclass, fnlwgt, education, education-num, marital-status, occupation, relationship, race, sex, capital-gain, capital-loss, hours-per-week, native-country, income`.
   - Read with `skipinitialspace=True`.
   - Skip the first line of `adult.test`.
3. Concatenate in that order. Strip the trailing "." from labels. Drop every row containing "?". Reset the index.
4. Apply S04, then S05 and S06 for each seed.

### 3.2 Outputs
- **`runs/adult/data/clean.csv`:** 45,222 rows.
- **`runs/adult/data/test.csv`:** 9,045 rows. Only `assoc/score.py` reads it.
- **Per seed:**
  - `s{s}/adult_n1000_s{s}.csv`: the 1,000 training rows in UCI column order, plus `SOURCE_LABEL="train"`. Integer columns stay integers.
  - `s{s}/mine_idx.json` and `s{s}/val_idx.json`: row indices into that file.
- **`results/ar/adult/data_manifest.json` (committed):** counts and sha256 of every file above.

### 3.3 Expected counts (all must match exactly)

| Quantity | Value |
|---|---|
| Raw rows | 48,842 (32,561 from `adult.data` + 16,281 from `adult.test`) |
| Rows containing "?" | 3,620 (2,399 + 1,221) |
| Clean rows | 45,222 |
| Clean labels | `<=50K` 34,014; `>50K` 11,208 |
| Pool / test | 36,177 / 9,045 |
| Per seed | 1,000 training rows = 500 mining + 500 validation |

The test file must be identical across seeds.

### 3.4 Optional equivalence check
The REFERENCE numbers were computed from `adult-all.csv`:
- URL: `https://raw.githubusercontent.com/jbrownlee/Datasets/master/adult-all.csv`
- sha256: `21e0ea2f925a00338929a8c86c27354c72ac1c79819bcca81c7d91c3d64218c2`

That file is `adult.data` followed by `adult.test`, without the trailing "." on labels and in the same row order. After the same cleaning, its frame must equal the clean frame value for value. Run this check only if the §4.8 regression fails. Download on the login node; compute nodes may lack internet access.

## 4. Transaction view and rules (CPU)

Port `reference/ar/assoc_audit.py`: keep its logic, restructure it into `assoc/`.

### 4.1 Itemization (S10–S14)
- **Columns.** All columns except the card's `transaction_exclude` (S10) and the near-constant columns (S14). The target is included. Adult: 13 columns, all except `fnlwgt` and `education-num`.
- **Categorical columns.** Each value becomes the item `col=value`, with whitespace stripped. A value that parses as a number is written with `%g` (so `2.0` and `2` give the same item). Adult's categorical columns are all text, so this changes nothing there.
- **Numeric columns** (the card's numeric types; Adult: `age`, `capital-gain`, `capital-loss`, `hours-per-week`). On the 1,000 training rows:
  1. Find the most frequent value m and its share.
  2. If the share is ≥ 0.20, m gets its own item (`col=<m>`) and the other values get 4 bins. Otherwise all values get 5 bins.
  3. Interior edges = the unique values of `numpy.quantile` (linear) at 1/k, …, (k−1)/k of the binned values. If there are fewer than 5k values, use a single bin.
  4. Labels are `col=<a`, `col=[a,b)` and `col=>=b`. Numbers are printed with `%g`.
  5. Assign values with `searchsorted(edges, x, side="right")`. Values out of range go to the end bins. Missing or non-numeric values become `col=NA`.
- **Parsing rule.** An item's column is everything before its first "=".
- **Frozen.** Bins are fitted once on the training rows. Mining, validation, test and every synthetic table use the same bins. Values never seen in the 1,000 rows are counted and excluded from scoring.

### 4.2 Mining (S20–S22), on the 500-row mining half
1. Run FP-growth with `min_support=0.02`, `max_len=3`.
2. For every frequent itemset with at least 2 items, and every item b in it whose column is not the target, form the rule A → b (A = the other items).
3. Keep the rule only if all of these hold:
   - confidence ≥ 0.5;
   - lift ≥ 1.2;
   - for a 2-item A: confidence > the confidence of each 1-item sub-rule + 0.02;
   - one-sided Fisher p ≤ 0.05 on the mining half (uncorrected).

### 4.3 Validation (S23)
For each candidate, take the 2×2 table on the validation half (A present/absent × b present/absent). Keep the rule if Holm rejects H0: odds ratio = 1, against the alternative odds ratio > 1, at α = 0.05 across all candidates.

### 4.4 Targets and groups (S24–S27)
1. **Targets.** For every validated rule, compute t on all 1,000 training rows, plus its Wilson 95% interval. Rules with t ≥ 0.98 are hard; the rest are soft.
2. **Duplicate removal (soft rules only).**
   - Order the soft rules by LHS size (ascending), then by region size on the training rows (descending).
   - Drop a rule if its region's Jaccard overlap with an already-kept rule that has the same consequent item is > 0.8.
3. **Target / held-out split.**
   - Take the distinct consequent columns of the kept soft rules and sort them alphabetically. Then shuffle them with `numpy.random.default_rng(s).shuffle`.
   - The first max(1, round(0.6 × count)) columns are target columns. Rules with those consequents are target rules; the rest are held-out rules.

### 4.5 Forbidden pairs (S28)
1. **Candidates.** Item pairs from different columns that never co-occur in the mining half, although the mining half's expected count under independence is ≥ 5 (500 · p_i · p_j).
2. **Confirmation.** Keep a candidate only if it also never co-occurs in the validation half.
3. **Test.** p = exp(−E_val), where E_val is the expected count in the validation half. Apply Holm at α = 0.05.

### 4.6 Outputs (committed)
`results/ar/<d>/rules/s{s}/` contains:
- `bins.json`: the frozen itemizer specification, including the columns left out by S14;
- `rules.json`: every validated rule with its LHS, RHS, mining and validation statistics, target, Wilson interval, hard/soft label and group;
- `forbidden.json`;
- `summary.json`: all counts.

### 4.7 Gate 1 (S29)
Gate 1 passes for seed s if at least 20 validated soft rules (before duplicate removal) have a target in [0.6, 0.97].

### 4.8 Regression targets (REFERENCE, Adult)
The port is correct only if it reproduces these counts exactly on Adult. They stay in the test suite, so every later change to the generic code is checked against them:

| Seed | Candidates | Validated | Hard | Soft | Soft after duplicate removal | Target | Held-out | Forbidden | Gate 1 count |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 457 | 137 | 10 | 127 | 108 | 67 | 41 | 11 | 103 |
| 1 | 449 | 154 | 6 | 148 | 129 | 88 | 41 | 10 | 105 |
| 2 | 455 | 157 | 11 | 146 | 120 | 97 | 23 | 10 | 102 |

Further seed-0 checks are in `status.md` §2.1:
- **Here, in B2:** the bin edges, the 112-item vocabulary, and the training-side Married → Male counts (mining, validation, all training rows).
- **Later, through `assoc/score.py` in B3:** the floor values and the test-side Married → Male counts, because only the scorer may read the test split.

## 5. Generators A and B

### 5.1 What they are
- **A (GReaT):** `pretrain.py` from `main`. It uses stock `be_great.GReaT`, because the authors' `CustomGReaT` was never published. It trains on the 1,000 rows plus 5,000 SMOTE rows.
- **B (vanilla ReTabSyn):** `DPOFeatureAndTarget.py` from `main`, starting from A. It applies Type I/II pairs (built from real and SMOTE rows) and the DPO-Positive loss with the S34 settings.

### 5.2 The only allowed edits to vanilla files

Add exactly these flags. When a flag is absent, the code must behave exactly as before.

**`pretrain.py`:**
- `--seed INT`: when given, passed to GReaT as the training argument `seed`.
- `--skip_final_sample`: when given, skip the final `sample()` and its CSV.

**`DPOFeatureAndTarget.py`:**
- `--seed INT`: passed to `DPOConfig(seed=...)`.
- `--learning_rate FLOAT`: passed to `DPOConfig(learning_rate=...)`.
- `--batch_size INT`: passed to `DPOConfig(per_device_train_batch_size=...)`.
- `--save_strategy STR`: passed to `DPOConfig(save_strategy=...)`.
- `--pair_split_seed INT`: passed to `dpo_dataset.train_test_split(..., seed=...)`.
- `--skip_final_sample`: skip the final `sample()` and its CSV.
- `--allow_degenerate_perturbation`: in `create_perturbed_dataset`, leave a column
  unperturbed for that pair when it offers no other value to perturb to, instead of
  raising. Two cases, both of which vanilla already guards in its target-only branch
  and neither of which it guards in the correlation branch: a **constant** column
  (`other_values` empty) and a numeric column whose quantile edges **collapse to one
  bin** (`other_quantiles` empty after the current bin is removed). The guard takes no
  random draw, so the pair is built from the row's own values. Absent, the code raises
  exactly where it raises today.

  This is a **deviation**, not a quirk fix: without it B cannot run at all on Adult
  (`status.md` §4.3, §6 Q14; the user's decision of 2026-10-13, option (a)). The flag
  defaults to OFF, so `git diff main` and the env check still prove the default path
  unchanged; every B command line records the flag, and every B manifest records how
  often the guard fired, on which columns, and how many pairs ended with
  `chosen == rejected`, split by cause.
- `--join_with_separator`: in `create_perturbed_dataset`, end the prompt with `","` and
  begin both completions with `" "`, so that `prompt + completion` reproduces GReaT's
  own text, `", ".join("<col> is <value>")`. An empty prompt has no junction and is left
  alone. Absent, the two are concatenated with nothing between them, exactly as today
  (audit quirk #1).

  This is a **deviation**, not a quirk fix, and the quirk's cost is measured rather than
  argued (`status.md` §2.12, §6 Q16; the user's decision of 2026-10-25). Trained on the
  unseparated text, B learns that a value is followed by the next column name: its mean
  probability of `","` at a column boundary is 0.7238 against A's 0.9333, and 0.142 at
  the first boundary. Four rows in five of B's Adult samples then failed to parse
  (0.8005 model, 0.6343 default), which stopped Gate 2 at its §9.1 precondition. The
  flag defaults to OFF, so `git diff main` still proves the default path unchanged; the
  flag is recorded in every B command line and every B manifest. Both B's are reported:
  the unseparated one as the finding about the published code, the separated one as the
  baseline C is compared against.

How to implement them:
- Build an extra-kwargs dictionary only from the flags that were given.
- Prove the default path is unchanged in two ways:
  - `git diff main` must show only these additions;
  - the env-check tiny run must still work with no new flags.

### 5.3 Commands for dataset d and seed s
Each job runs with its own run folder as the current directory, with absolute paths, after sourcing `slurm/ar/common.sh`. The commands are the same for every dataset; only `<d>` changes.

**A:**

```
python $REPO/pretrain.py --llm_name gpt2 --efficient_finetuning "" \
  --data_path $RUNS/<d>/data/s{s}/<d>_n1000_s{s}.csv --test_idx {s} \
  --duration 50 --batch_size 64 --save_steps 30000 --split_label --shuffle_data --N_aug -114514 \
  --checkpoint_dir $RUNS/<d>/phase1/s{s}/A --synth_data_dir $RUNS/<d>/phase1/s{s}/A/synth \
  --seed {s} --skip_final_sample
```

**B:**

```
python $REPO/DPOFeatureAndTarget.py --llm gpt2 \
  --data_path $RUNS/<d>/data/s{s}/<d>_n1000_s{s}.csv --test_idx {s} \
  --checkpoint_path <A's GReaT folder> --base_model_path <A's trained_base folder> \
  --output_dir $RUNS/<d>/phase1/s{s}/B/model --synth_data_dir $RUNS/<d>/phase1/s{s}/B/synth \
  --max_seq_len 512 --epochs 3 --dpo_data 0 --shuffle 1 --perturb_target_prob 0.5 --N_aug -114514 \
  --seed {s} --learning_rate 1e-4 --batch_size 64 --save_strategy no --pair_split_seed {s} --skip_final_sample
```

**Deriving A's folder names.** Take them from the naming code in `pretrain.py`: currently `great{llm}_checkpoint_{data_name}_{test_idx}` and `trained_base_{llm}_{data_name}_{test_idx}`. Verify this; do not hardcode it.

### 5.4 Checks after each job
For A and B:
- the CLAUDE.md success rule holds (`DONE`, manifest, outputs, a clean log);
- the model folders exist and load.

For B only:
- the trainer log has no NaN losses;
- `rewards/margins` rises over training.

Record the training wall time.

## 6. Sampling (`assoc/sample.py`): one sampler for A, B, C and the pools

1. **Rebuild the augmented frame** exactly as `DPOFeatureAndTarget.py` does:
   - the training CSV without `SOURCE_LABEL`;
   - plus `smote.generate_smote_synthetic(train, n_samples=5000, integer_columns=<integer columns>, random_state=42+s)`, concatenated.
     `<integer columns>` is built exactly as the vanilla scripts build it: every column whose dtype is one of `int64`, `int32`, `int16`, `int8` (`pretrain.py:88-92`, `DPOFeatureAndTarget.py:366-369`). Do not pass `None`: `smote.py:41-42` then rounds nothing, despite what its docstring says.

   Hash it with an order-invariant hash: sort the rows canonically before hashing. `pretrain.py` also shuffles rows, but the shuffle does not change the start distribution. For A and B, the hash must match the one the training wrapper recorded with the same helper.
2. **Build the model:**
   - create `GReaT(llm="gpt2")`;
   - set `.model` from the checkpoint (A: the `trained_base` folder; B: `B/model`; C: `C/model`);
   - call `_update_column_information(aug)` and `_update_conditional_information(aug, aug.columns[0])`.

   This mirrors `DPOFeatureAndTarget.py`. Do not modify `be_great`.

   Compute `max_length` (S42) here. If it exceeds 1,024 tokens, stop (S46).
3. **Apply the setting (S40):**
   - `model.generation_config.top_k = 0` (model setting) or `50` (default setting);
   - temperature 1.0 or 0.7;
   - `top_p = 1.0`.

   Log the effective generation config.
4. **Run the sampling loop,** mirroring be_great 0.0.9 `_legacy_sample`:
   - start tokens from `great._get_start_sampler("", None).get_start_tokens(100)`;
   - `model.generate(input_ids=..., max_length=L, do_sample=True, temperature=T, pad_token_id=50256)`;
   - decode with be_great's `_convert_tokens_to_text`.

   You own the loop, so you can count every sequence and seed it (S45).
5. **Parse** with your own parser, applied identically to every model:
   - split on ",", then on " is ";
   - take the first occurrence of each known column;
   - a row is valid if every card column is present (Adult: 15) and the card's numeric columns parse as numbers.

   Record each valid row's column order. Count failures by reason.

   This parser is stricter than be_great's: a value of "None" counts as a failure.
6. **Stop and write outputs.** Stop at exactly n valid rows, then write:
   - `samples.csv`: typed by the card, in the card's column order;
   - `order.csv`;
   - `sample_stats.json`: sequences generated, valid rows, failures by reason, failure rate, effective generation config, `max_length`, seed;
   - the manifest, then `DONE`.

## 7. Metrics

### 7.1 Association metrics (S50, S51)

**Notation for rule k = A_k → b_k:**
- c_k: test-split confidence (the truth);
- ĉ_k: the same ratio on the synthetic table;
- w_k: n_A(test) / n_test, the share of test rows inside A_k (Adult: n_test = 9,045);
- r_k: n_b(test) / n_test, the base rate of b_k.

A rule whose region is empty in either table is dropped from that table's metrics and counted as missing.

```latex
\text{MAE}=\frac{1}{K}\sum_k|\hat c_k-c_k|\qquad
\text{wMAE}=\frac{\sum_k w_k|\hat c_k-c_k|}{\sum_k w_k}\qquad
\text{Exag}=\frac{\sum_k w_k(\hat c_k-c_k)\operatorname{sign}(c_k-r_k)}{\sum_k w_k}
```

```latex
\text{ER}=\operatorname*{median}_{k\in S}\frac{1-\hat c_k}{1-c_k}\qquad
H=\frac{1}{|S|}\sum_{k\in S}\mathbf 1[\hat c_k\ge 0.99]\qquad
S=\{k:0.70\le c_k\le 0.97\}
```

- **Exaggeration sign.** Positive means the association is stronger than in real data, for both positive and negative associations.
- **Secondary metric.** Logit slope: weighted least squares of logit(ĉ) on logit(c), with probabilities clipped to [0.001, 0.999].

**Worked examples (used in the tests):**
- wMAE with weights 0.459 and 0.050 and errors 0.02 and 0.10 is 0.028. Plain MAE is 0.060.
- Exaggeration, (ĉ − c) × sign(c − r):

  | c | r | ĉ | Value |
  |---|---|---|---|
  | 0.888 | 0.669 | 0.950 | +0.062 |
  | 0.888 | 0.669 | 0.800 | −0.088 |
  | 0.10 | 0.30 | 0.05 | +0.050 |
  | 0.10 | 0.30 | 0.20 | −0.100 |

- Exception retention with c = 0.888 and ĉ = 0.979 is 0.19.
- Raking efficiency: weights 1, 1, 1, 5 give an effective sample size (ESS, §7.5) of 64 / 28 = 2.29.

The **floor** is the same set of metrics computed on the 1,000 real training rows, per seed.

### 7.2 Forbidden-pair violation rate
The share of rows containing at least one of the seed's forbidden pairs. Always report it next to the real test rate (REFERENCE seed 0: 0.63%).

### 7.3 Utility (S52, S56–S58)
The card's `target_type` selects the variant. Adult is binary.

**Common to all variants:**
- **Features:** all non-target columns (Adult: 14).
  - Categorical: `OneHotEncoder(handle_unknown="ignore")`.
  - Numeric: `StandardScaler`.
  - Both are fitted on the training table being evaluated.
- **Test set:** the dataset's test split (Adult: 9,045 rows).
- **Also report** the same metrics for the 1,000 real training rows (the real-data reference).
- **Note:** this is not the paper's evaluation protocol. Use it only for comparisons within this study.

**Binary (S52):**
- **Label:** the card's positive class → 1 (Adult: `income == ">50K"`). Rows with any other label value are dropped and counted.
- **Models:**
  - `LogisticRegression(max_iter=2000)`;
  - `GaussianNB()`;
  - `DecisionTreeClassifier(random_state=0)`;
  - `RandomForestClassifier(random_state=0)`;
  - `XGBClassifier(random_state=0, eval_metric="logloss")`;
  - `CatBoostClassifier(random_seed=0, verbose=0)`.
- **Metrics:**
  - AUROC for every model; NaN plus a flag if a training table has only one class;
  - ECE (15 equal-width bins on P(positive class)) and Brier score for logistic regression and XGBoost.

**Multiclass (S56):**
- **Labels:** encoded 0…K−1 in the card's class order. Rows with a label outside the card's classes are dropped and counted.
- **Models:** the six above; XGBoost uses `eval_metric="mlogloss"`.
- **Probabilities** are aligned to the card's class list. A class missing from a training table gets probability 0 and a flag.
- **Metrics:**
  - macro one-vs-rest AUROC for every model; a class absent from the test split is left out of the macro average and flagged;
  - top-label ECE (15 equal-width bins on the largest predicted probability, compared with whether that class is correct) and multiclass Brier (the mean over rows of Σ_k (p_k − y_k)²) for logistic regression and XGBoost.

**Regression (S57):**
- **Models:** `LinearRegression()`, `DecisionTreeRegressor(random_state=0)`, `RandomForestRegressor(random_state=0)`, `XGBRegressor(random_state=0)`, `CatBoostRegressor(random_seed=0, verbose=0)`.
- **Metrics:** R² and RMSE for every model.

**Primary utility (S58):** the mean over models of AUROC (binary), macro AUROC (multiclass) or R² (regression). §9–§11 use it for every utility comparison.

### 7.4 Privacy (S53)
- **DCR** (distance to closest record):
  - Represent each row as one-hot categoricals (categories taken from the 1,000 training rows; unseen values are all zeros) plus numerics min-max scaled by the training rows.
  - Use Euclidean distance to the nearest of the 1,000 training rows.
  - Report the median and the 5th percentile.
- **Exact-copy share:** synthetic rows identical to a training row in every column (Adult: 15).
- **Reference values for the same metrics:**
  - the test rows against the training rows (the holdout reference);
  - the SMOTE-augmented frame's copy share.

### 7.5 Filter efficiency (D1–D3)

| Metric | Definition |
|---|---|
| Keep rate (D1) | Kept rows / pool rows |
| Acceptance (D2) | Accepted rows / pool rows, keeping row i with probability w_i / max w |
| Rows generated per kept row | 1 / acceptance |
| Duplicate share (D3) | 1 − (distinct pool rows drawn / draws) |
| ESS fraction | (Σw)² / (Σw²) / pool size |

### 7.6 Sampling diagnostics
- the parse-failure rate per table;
- per rule, the share of rows whose consequent column was generated after all its LHS columns;
- the calibration error split by that order.

### 7.7 Fidelity (S54, implemented after the Gate 2 essentials)
Compute in-house, following the SDMetrics definitions:
- **Shape:** for numeric columns, 1 − the KS statistic; for categorical columns, 1 − TVD.
- **Corr:**
  - numeric–numeric pairs: 1 − |ρ_real − ρ_syn| / 2;
  - categorical–categorical pairs: 1 − TVD of the normalised contingency tables;
  - mixed pairs: bin the numeric column (with the frozen bins) and treat the pair as categorical.

## 8. Phase 1 (audit), per dataset

### 8.1 Order
1. Pass Gate 1 for all seeds and commit the rule sets.
2. Run the smoke test (`runs/<d>/smoke/`, tiny sizes, not results). §5.4 and §6 checks must pass.
3. Settle open questions Q2–Q5 (`status.md` §6) before the first tag; they then hold for every dataset. Commit protocol, status, configs (including the dataset's CONFIRMED card) and rule sets. Tag `phase1-prereg-<d>`.
4. Seed 0 full chain (this is also the timing run): A0 → B0 → 4 sampling tasks → scoring. Set each job's `--time` to about 2× its measured duration.
5. Seeds 1 and 2: the same chain.
6. Optional: B_lib (S38).
7. Score all tables, plus the floor and the real-data utility reference.

### 8.2 Run matrix

| Job | Per seed | Total |
|---|---|---|
| Train A | 1 | 3 |
| Train B | 1 | 3 |
| Sample: {A, B} × {model, default}, 10,000 rows each | 4 | 12 |
| Score | 1 (CPU) | 3 |
| B_lib, plus its model-setting sample (optional) | seed 0 only | 2 |

## 9. Gate 2

Gate 2 is applied to each dataset separately (S62).

**Since 2026-10-28 (the user): gates are checks, not deciders.** Gate 1, Gate 2 (including its
preconditions), the lever check's escalation and the go/no-go are still computed exactly as below,
with the same thresholds, but none of them stops a run: every stage runs on every dataset, and each
verdict is reported in one line beside the results. Where the text below says "stop", read "note".

### 9.1 Preconditions (all must hold)
- All 12 tables are complete and verified, with exactly 10,000 rows each.
- The parse-failure rate is below 5% in every table (S55).
- Utility sanity: B's primary utility (S58), averaged over the 3 seeds, is no more than 0.01 below A's.

If a precondition fails, stop and report. Do not interpret calibration.

### 9.2 Rules
Apply these mechanically to **target rules, model setting**. Report the default setting alongside.

| Outcome | Condition |
|---|---|
| GO | Any of: (a) B's wMAE ≥ floor_s + 0.02 for every seed s; (b) B's **floor-relative** exaggeration (B's exaggeration − floor_s's exaggeration) has the same sign in every seed, with magnitude ≥ 0.01 in every seed; (c) B's median exception retention is outside [0.8, 1.25] in every seed |
| GO, strongest case (flag it) | B's wMAE ≥ A's wMAE + 0.02 in every seed: ReTabSyn's DPO itself distorts association strength |
| STOP: no problem | For both A and B, in every seed: wMAE ≤ floor_s + 0.01, \|exaggeration − floor_s's exaggeration\| < 0.01, retention within [0.8, 1.25] |
| STOP: sampler only | No GO condition holds in the model setting, but one holds in the default setting. Report the sampler effect; the method is not needed |
| Mixed | Anything else. Report it and ask the user |

**Settled by the user on 2026-10-11 (Q2, Q3; `status.md` §6, §7). Both readings are now binding and are fixed before any result:**
- **Q2, floor-relative exaggeration.** Condition (b) and the exaggeration test in the "STOP: no problem" row both subtract the floor's own exaggeration (REFERENCE seed 0: +0.012 for target rules), because the floor's exaggeration is selection bias, not a model defect. A model that merely copies the 1,000 training rows therefore cannot trigger GO on condition (b). The per-seed floor exaggeration is reported next to every value.
- **Q3, every seed.** Condition (c) requires the median exception retention to be outside [0.8, 1.25] in **every** seed, matching conditions (a) and (b).

Write `docs/ar/<d>/gate2.md`:
- the inputs, with artifact paths;
- each condition evaluated per seed;
- the verdict;
- the default-setting comparison.

Then wait for the user.

## 10. Phase 2 (per dataset, whatever Gate 2 says; its verdict is a note, §9)

### 10.1 Lever check (first)
1. **Find the determining column.** For each target rule A → b, using the training rows only: Z is the column (neither b's column nor an LHS column) that puts P(b | A, Z=z) at ≥ 0.95 or ≤ 0.05 for the largest share of region rows. Only strata with ≥ 5 rows count. Keep Z if that share is ≥ 0.8.
2. **Decompose the error.** On B's model-setting pool, split the gap into a within-stratum part and a mix part:

   ```latex
   \hat c - t=\sum_z \hat P(z|A)\big[\hat P(b|A,z)-P(b|A,z)\big]+\sum_z\big[\hat P(z|A)-P(z|A)\big]P(b|A,z)
   ```

   Here P comes from the training rows and P̂ from the pool.
3. **Classify and report.** Label each rule "within", "mix" or "no Z". If rules whose error is mainly "mix" carry most of B's gap, stop and ask the user. Adapting the method is a research decision.

### 10.2 Pools
Per seed, 30,000 rows from B in the model setting.

### 10.3 D1: hard filter
Drop rows that contain a forbidden pair, or that violate a hard rule with target = 1.0. Then take the first 10,000 kept rows.

Note: some zero-exception hard rules are soft in the test split (`status.md` §2.1), so D1 removes some legitimate rows.

### 10.4 Raking
Start with all weights at 1. Cycle through the target rules. Inside each region A_k:
- multiply the rows with b by t_k · W_A / W_b;
- multiply the rows without b by (1 − t_k) · W_A / W_¬b.

Accumulate λ_k += log(a_1 / a_0), where a_1 and a_0 are those two multipliers. Mark a rule as stuck if its region has no rows with b, or no rows without b. Stop when every rule is within 1e-4 of its target, or after 200 sweeps.

### 10.5 D2 and D3
- **D2:** accept row i with probability w_i / max w. Keep up to 10,000 accepted rows and record the count.
- **D3:** draw 10,000 rows with replacement, with probability ∝ w.

### 10.6 C
0. **Joint mode is the method** (S71, user, 2026-10-28). Single-value pairs can only tilt
   P(value | context); they cannot change how many rows of each kind B generates, which is
   the "mix" part of B's error measured in §10.1 (`status.md` §2.19). Whole-row pairs whose
   preference is the raking weight put the DPO optimum at B's distribution times the raking
   weights -- D3's distribution, generated by the model itself. Validated on Adult before
   being written here: a coin-flip control (same pairs, random preferred row) recovers
   none of the gain at the untuned point (§2.21), and the codebase rebuilds the validated
   pairs byte for byte (`tests/test_cjoint.py`). Steps 1-2 below are single mode's and
   still hold for it; joint mode uses the same trainer, loss and checks.
1. Pairs follow S71–S73 and `research_spec.md` §6. Port `reference/ar/retabsyn_calibration.py`:
   - `build_calibration_pairs` with `combine="sum"`;
   - `SoftPreferenceCollator`;
   - `CalibratedDPOPositiveTrainer`.

   That code's trainer was never executed (`status.md` §2.5).
2. Before training, all four tests must pass:
   - with q = 1, the loss equals `DPOPositiveTrainer`'s loss exactly;
   - `pref_prob` survives TRL 0.13 preprocessing and reaches the loss;
   - a decoded pair shows ", " at the prompt/completion junction;
   - a ~20-pair overfit run moves P(b | context) in the direction of λ.
3. Training uses the policy = B and reference = frozen B, with the settings from S74.
4. Sample C in both settings (10,000 rows each).

### 10.7 Tuning C (S74)
1. Propose a small grid of learning rate, epochs and batch size for seed 0.
2. **Selection rule:** the lowest target-rule wMAE, measured on a fresh 10,000-row model-setting sample against the **1,000-row targets t_k**.
3. **Guard:** the primary utility (S58) must not drop by more than 0.01. Measure this guard by training on the synthetic table and testing on the **1,000 real training rows**.
4. Never use the test split or held-out rules for tuning.
5. Claude Code proposes the grid in Prompt 5 (roadmap B4); the user approves it once; the approved grid goes into `configs/ar/phase2.yaml` and then serves every dataset unchanged (S74, user, 2026-10-11).
6. **One round only (S75).** After the fresh measurement in step 2 there is no second round of pair building or training.
7. **Noise gate (S76), single mode only.** Before building pairs, drop every target rule whose confidence on B's pool lies inside that rule's Wilson 95% interval (S24), and record the dropped rules in the run outputs.
8. **Sampling guard (joint-mode grid, 2026-10-28).** Each point samples at most
   `tuning.max_sample_factor` (3) times as many sequences as rows it needs; a point that
   comes up short has broken the row format and is never selected (§2.18).

### 10.8 E (extra SFT): not run (S77)
Extra likelihood training on real rows from the target-rule regions was considered and **dropped** (user, 2026-10-11). It is not part of the run matrix. Adding it later would be a new decision, recorded in `status.md` §7.

### 10.9 Run matrix (per seed)

| Item | Count |
|---|---|
| Pool | 1 |
| D1, D2, D3 | 1 each (CPU) |
| C training | 1 |
| C samples (model, default) | 2 |
| Scoring | 1 |

Seed 0 also runs the tuning grid first. There is no E and no second round (S75, S77).

## 11. Go / no-go after Phase 2

Apply mechanically to the model setting, per dataset (S62). The operational readings marked † were confirmed by the user on 2026-10-11 as written here (Q4; `status.md` §6, §7), so they are binding and fixed before any result.

| Verdict | Condition |
|---|---|
| Promising | All of: (1) in every seed, wMAE_B − wMAE_C ≥ 0.5 × (wMAE_B − floor_s); (2) C's exception retention within [0.8, 1.25] in every seed; (3) C's primary utility (S58) ≥ B's − 0.01; (4) privacy not worse†: C's exact-copy share ≤ B's + 0.01 and C's median DCR ≥ 0.95 × B's; (5) C beats D2/D3 on cost or on held-out rules†. Cost: C's target wMAE is ≤ D2's + 0.01 while D2's acceptance is < 30% and D3's duplicate share is > 5%. Held-out: C's held-out wMAE is below both D2's and D3's in every seed |
| DPO adds little | D2 or D3 reach C's target wMAE (within 0.01) at acceptable cost: D2 acceptance ≥ 30%, or D3 duplicates ≤ 5% |
| Abandon | C cannot reduce B's target wMAE without losing > 0.02 of primary utility, or C's improvement over B changes sign across seeds |
| Otherwise | Report and ask |

Write `docs/ar/<d>/phase2.md` and wait for the user.

## 12. Reporting requirements

**Tables:**
- per dataset: per-seed values plus mean ± SD;
- each number labelled ACTUAL, with its artifact path;
- REFERENCE, TOY and STAND-IN evidence in a separate, labelled section;
- when more than one dataset has been run: a cross-dataset summary table (one row per dataset: Gate 1 count, Gate 2 verdict, B's and the floor's target wMAE and exaggeration, and the go/no-go verdict if Phase 2 ran). Never pool metrics across datasets.

**Plots** (`results/ar/<d>/figures/`; cross-dataset plots in `results/ar/figures/`):
1. Calibration scatter: real versus synthetic confidence, one panel per method × setting, point size = w_k, colour = target / held-out / hard.
2. wMAE bars for target and held-out rules, with the floor line and seed error bars.
3. Exception-retention boxplots.
4. Model setting versus default setting.
5. wMAE versus primary utility (S58).
6. wMAE versus rows generated per kept row (Phase 2).
7. Cross-dataset: B's target wMAE minus the floor, one bar per dataset, with seed error bars.

**Also include:**
- a "what is and is not shown" claims table;
- deviations from this protocol, each with its decision-log entry;
- the exact commands, the git commit and tags, and the environment lock hash.

## 13. Generality: dataset cards and generic rules

The code is the same for every dataset; datasets differ only in their cards. Adult is the reference dataset: its REFERENCE checks prove the generic code, and they stay in the test suite.

**G1. Cards are the only source of dataset values (S09).**
- `assoc/` and `slurm/ar/` contain no dataset names, column names, values or counts. Every entry point takes `--dataset <d>` and reads `configs/ar/datasets/<d>.yaml`.
- A test scans `assoc/` and `slurm/ar/` for string literals equal to any card's column names or target classes, and fails on a match. Exceptions go in an allow-list inside the test, each with a reason.
- The card fields and each dataset's facts are in `datasets.md`.

**G2. Loading and splitting.** One generic loader; §3 is its Adult instance. In this order:
1. Read the card's `source` files in order, with its reader options, and check their sha256 values. If a source file has a `SOURCE_LABEL` column, drop it; the generic split replaces it.
2. Remove the card's `drop_columns`.
3. Apply the card's NA markers and value fixes. Drop every row with a missing value (Adult: rows containing "?").
4. Apply `target_classes`: merge classes, then drop the rows of dropped classes.
5. Put the columns in the card's order: the first column is the start column (S41), the last is the target.
6. Apply S17. Store whole-number numeric columns as integers. Write each `text_codes` column as text codes: `c` followed by the integer code (2.0 → `c2`; a value that is not a whole number is an error). The vanilla code then treats that column as categorical (SMOTE buckets, the correlation matrix, Type I/II value draws), as it treats Adult's text columns.
7. Split with the card's `split` values (S04–S06; Adult: `test_size` 0.2, `random_state` 42, `n_train` 1,000).
8. Compare every count with the card's `expected` values. Stop on any mismatch.

Outputs follow §3.2, under `runs/<d>/data/` and `results/ar/<d>/data_manifest.json`.

**G3. Types (S15).** A CONFIRMED card gives every column's type. The code never infers types at run time; S15's inference is used only by the profiler, to draft a card.

**G4. Transaction view and rules.** §4 applies unchanged, with the card's numeric columns, `transaction_exclude` and target. S14 removes near-constant columns per seed. The target column is itemized like any other column (a numeric target is binned). It may appear in a rule's LHS and is never a consequent.

**G5. Profiler (S16).** `python -m assoc.profile --dataset <d>`. It runs on a DRAFT card to inform the card's decisions, and on the Adult card as a check (below). It writes `results/ar/<d>/profile.md` and `profile.json` (inside a smoke test, under `runs/<d>/smoke/` instead). Its findings are flags for the user; it changes nothing by itself.
- **Part A: the whole source file, one column at a time.**
  - It reports each column's dtype, number of distinct values, 10 most frequent values with their shares and, for numeric columns, the minimum and the 5 largest distinct values (survey special codes such as 77, 88 or 99 show up there), plus the target's class counts.
  - It computes no statistic that involves two columns. Part A is the only step besides data preparation that sees rows that will fall in the test split.
  - It feeds the row-level decisions: NA markers, value fixes and the target definition.
- **Part B: the pool only** (the non-test rows of the draft card's split; never the test rows):
  - S15's type proposal for every column;
  - the top-value share of every column;
  - single-column dependencies: for each ordered column pair (X, Y), the share of rows whose Y equals the most common Y for their X value. Flag a pair with share ≥ 0.99 when X averages at least 5 rows per distinct value;
  - multi-column determination: for each column, a decision tree (`random_state=0`, `min_samples_leaf=5`) trained on one half of the pool (`train_test_split(pool, test_size=0.5, random_state=0)`) to predict the column from all other columns (categorical one-hot, numeric as is), scored on the other half. Flag accuracy (categorical) or R² (numeric) ≥ 0.999;
  - single-column leakage: the target predicted from one column alone, by that column's per-value target mean or class shares, in sample; numeric columns are cut into at most 20 quantile bins (`pandas.qcut(x, 20, duplicates="drop")`). Flag AUROC (binary), macro AUROC (multiclass) or R² (regression) ≥ 0.99;
  - the SMOTE check: on the seed-0 training rows, run the augmentation exactly as in §6 step 1, and report for each categorical column the share of SMOTE values that never occur in the training rows. If the card has `text_codes`, report it both with and without them;
  - GPT-2 token counts: the longest serialized row of the seed-0 augmented frame, and the resulting S42 `max_length` (S46).
- **REFERENCE check on Adult** (`status.md` §2.1). Part B must:
  - flag exactly `education` ↔ `education-num` (dependency share 1.000; determination accuracy 1.000 and R² 1.000);
  - find no column with a top-value share ≥ 0.99 (highest: 0.953, `capital-loss`);
  - flag no leakage (highest single-column AUROC: 0.778, `relationship`).
- If the user overrides a row-level decision, re-run Part B and present again any column-level recommendation that changed.

**G6. Utility by target type (S52, S56–S58).** §7.3. Every utility comparison in §9–§11 uses the primary utility (S58).

**G7. Context limit (S46).** The profiler (seed 0) and `submit_phase1.sh --dry-run` (every seed) compute S42's `max_length` from the augmented frame. If it exceeds 1,024 tokens, stop and ask before any GPU job.

**G8. Paths, tags and run matrices.** Everything is per dataset: `runs/<d>/`, `results/ar/<d>/`, `docs/ar/<d>/` and the tag `phase1-prereg-<d>`. The run matrices (§8.2, §10.9) apply to each dataset. `runs/env_check/` and the REFERENCE tests use Adult.

**G9. Gates per dataset (S62).** Gate 1 (S29), the Gate 2 preconditions (§9.1), Gate 2 (§9.2) and the go/no-go (§11) are applied to each dataset separately, with the same thresholds and the same Q2–Q5 answers.
- If Gate 1 fails for any seed, report it beside that dataset's results; the dataset still runs (§9, 2026-10-28).
- Never change a threshold for a dataset.
- Never claim a result from one dataset for another, and never pool metrics across datasets.

**G10. Card lifecycle.**
1. A card starts as DRAFT, written from `datasets.md`.
2. Its open decisions are settled with the user (Adult's in Prompt 1, the others' in Prompt 3, later additions in Prompt 7) and recorded in `status.md` §7.
3. The card is marked CONFIRMED and committed. Its values are then binding, like §1.

A dataset's prereg tag requires its CONFIRMED card to be committed. A DRAFT card may be used only for profiling and smoke tests:
- the profiler's report is the evidence for the card decisions, so it is committed to `results/ar/<d>/profile.*` and records the card's status and sha256;
- smoke-test outputs (including a profiler run inside a smoke test) stay in `runs/<d>/smoke/` and are labelled SMOKE.

**G11. How the generic code is proven.**
- **Adult:** the §4.8 table, the seed-0 checks in `status.md` §2.1 and the G5 REFERENCE check pass after every change. Tests that need the prepared Adult data fail, rather than skip, when it is missing.
- **Other cards:** data preparation, the profiler and rule mining run end to end on the wilt DRAFT card (SMOKE) and on every CONFIRMED card (roadmap B2); `run_phase1.sh --smoke` runs on every CONFIRMED card (B5).
- **Other target types:** the scorer is tested on tiny hand-made multiclass and regression tables with hand-computed expected values (roadmap B3).
