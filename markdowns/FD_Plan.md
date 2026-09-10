# ReTabSyn → Functional Dependency Enforcement: Findings & Implementation Plan

**Written:** 2026-09-07
**Branch at time of writing:** `exp/adult_fds`
**Repo root:** `/u/student/2023/es23btech11010/ReTabSyn`

> **Note:** this file lives in `markdowns/` (lowercase), which is gitignored, but
> the file itself is tracked via `git add -f`. Edits to it need an explicit
> `git add markdowns/FD_Plan.md`.

---

# ⚠️ PHASE NUMBERING WAS REVISED — 2026-09-10

**The phase numbers in Part D below are the ORIGINAL plan. Work did not follow
them, and the numbering has been redefined to match what was actually done.**

The original plan treated DPO as Phase 4, reached only after constrained
decoding (Phase 2) and an SFT ablation (Phase 3). In practice the assignment was
to measure synthetic data quality *before and after DPO*, so DPO was built first
and the two intermediate ablations were skipped. Phase numbering now reflects
that.

## Current numbering

| Phase | What it is | Status |
|---|---|---|
| **Phase 1** | **DPO at its simplest.** Prepare datasets, measure the pretrained model, run DPO, measure again. Covers "before DPO" and "after DPO". | ✅ done on adult, university, business_licenses |
| **Phase 2+** | Refinements on top of Phase 1 — each variation of the DPO recipe is its own phase. | not started |

Phase 1 absorbed what the original plan called Phase 0 (enablement), Phase 1
(measurement), and Phase 4 (Type III perturbation + cell-scoped DPO).

The original Phase 2 (constrained decoding) and Phase 3 (SFT ablation) are
**not abandoned** — they are ablations that justify *why* a better DPO is needed,
and they remain worth running before write-up. They are simply not numbered
steps on the main path any more. Their specifications in Part D are still valid.

## What Phase 1 actually delivered

Per dataset, two measured points using the same six metrics at three
temperatures:

- **Phase 1 before DPO** — the pretrained GReaT model
- **Phase 1 after DPO** — the same model after DPO with Type I + Type II +
  Type III preference pairs

## Naming — read this before starting Phase 2

Run directories are `runs/<dataset>/<run_id>/`. Phase 1 used:

| run_id on disk | what it actually is |
|---|---|
| `phase1_baseline` | Phase 1 **before** DPO — the pretrained model |
| `phase1_baseline_after_dpo` | Phase 1 **after** DPO — Type I + II + III |

`phase1_baseline` predates this renumbering and the word "baseline" is
vestigial; it means "before DPO". These names are **kept as they are** so the
existing `runs/` tree and the `run_id` column in `runs/all_runs.csv` stay
consistent with each other. Renaming would require moving directories and
rewriting that column together, and the results table has already been
corrupted once by a schema change mid-project.

**Convention for Phase 2 onward — do not repeat the Phase 1 naming.** A run_id
must say what the run *is*, never which numbered step of a plan produced it,
because step numbers get revised and directory names do not:

```
phase2_type3_10pct          not  phase2_baseline_after_dpo_v2
phase2_type3_scaled         not  phase2_new
phase3_constrained_decode   not  phase3_baseline
```

Pass it explicitly: `scripts/pretrain.sh <dataset> <run_id>`. The default in
`scripts/config.py` is still `phase1_baseline`, so omitting it silently reuses
the Phase 1 directory and overwrites results.

## Candidates for Phase 2 onward

Ordered by what the Phase 1 results actually motivate:

1. **Lower the Type III proportion.** At 30% the malformed rate rose from 0.44%
   to 84% on university and 0.61% to 13% on business_licenses. Cell-scoped pairs
   have completions two characters long, so the model stopped seeing whole rows.
   Try 10% or less, and check whether the IPM gain survives.
2. **Scale the Type III share to row width.** Damage rose with column count
   (12 cols mild, 19 cols catastrophic), suggesting the proportion should not be
   a constant across datasets.
3. **Recover downstream utility.** Adult lost 25% of F1 (0.61 → 0.46) for no
   violation-rate gain. Whether that is inherent to cell-scoped DPO or an
   artifact of the mix is unresolved.
4. **Constrained decoding** (original Phase 2) as the free baseline any trained
   method must beat.
5. **SFT ablation** (original Phase 3) to establish whether preference learning
   is needed at all.

---

## 0. How to read this document

This document assumes **no prior familiarity with this repository**. It is in four parts:

| Part | What it gives you |
|---|---|
| **Part A — Orientation** | Where every piece of code lives, including the code that is *not* in this repo but does most of the work. Read this first. |
| **Part B — Findings** | What the existing pipeline actually does, function by function. |
| **Part C — Blockers** | Bugs and structural problems found (three verified by running the code). Read before writing anything. |
| **Part D — The Plan** | Phases 0–7. Each phase says exactly which file, which function, what to add, and how to check it worked. |

**The single most important thing to understand before touching anything** is in
Part B §B.3 and Part D Phase 4: TRL's DPO loss sums log-probabilities over
whatever you put in the `completion` field. That one fact determines the whole
design of the FD loss.

---

# PART A — ORIENTATION

## A.1 The repository is small; the important code is not in it

This repo has only **five Python files**. Most of the machinery — tabular
serialization, column permutation, sampling, the DPO loss itself — lives in two
**installed pip packages**. You will be reading and subclassing those constantly.

### A.1.1 Files in the repo

| Path | Lines | What it does |
|---|---|---|
| `pretrain.py` | 187 | **Stage 1 entrypoint.** Loads a CSV, SMOTE-augments it, fine-tunes GPT-2 via GReaT, saves checkpoints, samples synthetic rows. |
| `DPOFeatureAndTarget.py` | 570 | **Stage 2 entrypoint.** Builds preference pairs (`create_perturbed_dataset`), runs DPO, samples again. This is where Type I / Type II perturbation lives. |
| `DPOUtils.py` | 374 | `DPOPositiveTrainer` (the DPO-Positive λ term), sequence-length helper, and `train_and_predict` (downstream-utility eval — **currently dead code, never called**). |
| `feature_correlation.py` | 187 | Builds a mixed-type correlation matrix (Pearson / Theil's U / correlation ratio). Used only by Type II perturbation. **Requires `dython`, which is not installed.** |
| `smote.py` | 113 | SMOTE-style augmentation of the training split. |

Shell / job entrypoints:

| Path | What it does |
|---|---|
| `runPretrain.sh` | Activates conda, sets config as **bash variables**, calls `pretrain.py`. |
| `runFinetuneFeatureTarget.sh` | Same pattern, calls `DPOFeatureAndTarget.py`. **Activates the wrong env (`rluf`, should be `retabsyn`) — see C.11.** |
| `slurm/pretrain.sbatch` | SLURM wrapper that `cd`s to the repo and runs `runPretrain.sh`. |

Data:

| Path | Contents |
|---|---|
| `csv/example/wilt.csv` | The only dataset present. 4839 rows, 5 float columns + a `class` column. |

**There is no Adult dataset, no config files, no tests, and no evaluation module.**

### A.1.2 The installed packages that actually matter

Environment root: `/u/student/2023/es23btech11010/.conda/envs/retabsyn`
Package dir: `.../lib/python3.10/site-packages/`

> 📂 **You cannot see these in VS Code by default — see A.1.3 below for the fix.**
> Once the `vendor/` symlinks exist, every path in the two tables below resolves
> as `vendor/<path>`, e.g. `vendor/be_great/great_dataset.py:62`.

**`be_great` version 0.0.9** — the GReaT tabular-LM implementation.

| File | Key contents |
|---|---|
| `be_great/great.py` (795 lines) | `class GReaT`: `fit()` :136, `sample()` :187, `_guided_sample()` :245, `_legacy_sample()` :412, `great_sample()` :541, `save()` :672, `load_from_dir()` :715, `_update_column_information()` :745, `_update_conditional_information()` :750, `_get_start_sampler()` :764 |
| `be_great/great_dataset.py` (97 lines) | `class GReaTDataset` :10 — `_getitem()` :51 is **where a row becomes text and where column permutation happens** (`random.shuffle` at :62). `GReaTDataCollator` :81. |
| `be_great/great_utils.py` (192 lines) | `_convert_text_to_tabular_data()` :82 — **parses generated text back into a DataFrame**. `_encode_row_partial()` :117. |
| `be_great/great_trainer.py` (47 lines) | `class GReaTTrainer(Trainer)` :21 — only overrides `get_train_dataloader` to stop HF removing "unused" columns. |
| `be_great/great_start.py` (170 lines) | `CategoricalStart` / `ContinuousStart` / `RandomStart` — build the *first* tokens for sampling. |

**`trl` version 0.13.0** — HuggingFace's RL library. The DPO trainer is here.

| File | Key contents |
|---|---|
| `trl/trainer/dpo_trainer.py` (1494 lines) | `PreferenceCollator` :82, `class DPOTrainer` :158, `__init__` :202, `tokenize_row` :544 (**EOS appended at :587**), `_set_signature_columns_if_needed` :677, `concatenated_inputs` :813, `dpo_loss` :882, **`concatenated_forward` :1069 ← the log-prob computation**, `get_batch_loss_metrics` :1210, `compute_loss` :1258 |
| `trl/trainer/dpo_config.py` (208 lines) | `DPOConfig` dataclass — all knobs (`beta`, `loss_type`, `max_length`, `max_prompt_length`, `max_completion_length`, `precompute_ref_log_probs`, `rpo_alpha`, …) |

Other relevant versions: Python 3.10.21, PyTorch 2.6.0+cu118, Transformers 4.48.0, Datasets 5.0.1.

### A.1.3 ⭐ Making `be_great` and `trl` visible in VS Code

Your VS Code workspace root is `/u/student/2023/es23btech11010/ReTabSyn`, but
these two packages live in the conda environment:

```
/u/student/2023/es23btech11010/.conda/envs/retabsyn/lib/python3.10/site-packages/be_great
/u/student/2023/es23btech11010/.conda/envs/retabsyn/lib/python3.10/site-packages/trl
```

That is outside the workspace, so they do **not** appear in the file explorer.
You will be reading them constantly. Three ways to fix it — option 1 is already
done for you.

#### Option 1 (done) — `vendor/` symlinks inside the repo

```bash
cd /u/student/2023/es23btech11010/ReTabSyn
SP=/u/student/2023/es23btech11010/.conda/envs/retabsyn/lib/python3.10/site-packages
mkdir -p vendor
ln -sfn $SP/be_great vendor/be_great
ln -sfn $SP/trl      vendor/trl
```

`vendor/` is in `.gitignore`, so nothing gets committed. In the VS Code explorer
you now have:

```
ReTabSyn/
  vendor/
    be_great/   great.py  great_dataset.py  great_utils.py  great_trainer.py  great_start.py
    trl/        trainer/dpo_trainer.py  trainer/dpo_config.py  ...
```

Every `file:line` reference in this document resolves directly, e.g.
`vendor/be_great/great_dataset.py:62` is the `random.shuffle` line, and
`vendor/trl/trainer/dpo_trainer.py:1069` is `concatenated_forward`.

> ⚠️ **These are live symlinks, not copies. Editing a file under `vendor/` edits
> the actually-installed package** for every project using this environment, and
> `pip install --force-reinstall` would silently wipe your edits. **Treat
> `vendor/` as read-only.** All the changes in this plan are made by *subclassing*
> these packages from files in the repo root (`custom_begreat.py`, `DPOUtils.py`)
> — you never need to modify `vendor/` itself.
>
> To make that hard to get wrong, add to `.vscode/settings.json`:
> ```json
> { "files.readonlyInclude": { "vendor/**": true } }
> ```

To remove the symlinks later: `rm vendor/be_great vendor/trl` (this deletes only
the links, never the real packages — but use `rm`, not `rm -r`, on a symlink).

#### Option 2 — multi-root workspace (nothing added to the repo)

In VS Code: **File → Add Folder to Workspace…**, then pick
`/u/student/2023/es23btech11010/.conda/envs/retabsyn/lib/python3.10/site-packages`.
You get a second top-level folder in the explorer. Downside: it shows *all* ~200
installed packages, which is noisy.

#### Option 3 — jump to definition (best for day-to-day work)

Point VS Code at the right interpreter and let it navigate for you:

1. `Ctrl+Shift+P` → **Python: Select Interpreter**
2. Choose `/u/student/2023/es23btech11010/.conda/envs/retabsyn/bin/python`

Now in `pretrain.py`, put the cursor on `GReaT` in `from be_great import GReaT`
and press **F12** (or Ctrl+Click) — VS Code opens `great.py` at the class. Same
for `DPOTrainer` in `DPOUtils.py`. **Shift+F12** finds all references.
This also turns on autocomplete for `GReaT.fit(...)` etc., which is worth having
regardless of which option you use for browsing.

#### Reading them from the terminal

```bash
export HOME=/u/student/2023/es23btech11010
source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh
conda activate retabsyn

REPO=/u/student/2023/es23btech11010/ReTabSyn
BG=$REPO/vendor/be_great
TRL=$REPO/vendor/trl/trainer

sed -n '1069,1210p' $TRL/dpo_trainer.py     # the DPO log-prob computation
sed -n '51,72p'     $BG/great_dataset.py    # row -> text + column permutation
sed -n '412,540p'   $BG/great.py            # _legacy_sample
grep -n "    def "  $TRL/dpo_trainer.py     # outline every method
```

Or ask Python where a file is, which never goes stale:

```bash
python -c "import be_great, trl; print(be_great.__file__); print(trl.__file__)"
```

## A.2 How the pipeline runs today (end to end)

```
  csv/example/wilt.csv
          |
          v
  [ runPretrain.sh ]  -- bash vars --> pretrain.py
          |
          |  train_test_split(0.2)  (or SOURCE_LABEL column if present)
          |  SMOTE augment train split          (smote.py)
          |  cond_col = train.columns[0]
          v
  GReaT(llm="gpt2").fit(train, conditional_col=cond_col)
          |     -> internally: GReaTDataset._getitem serializes each row as
          |        "colA is v1, colB is v2, ..." with a RANDOM column order,
          |        fresh permutation every epoch
          v
  checkpoints/greatgpt2_checkpoint_wilt_0/     (GReaT config.json + model.pt)
  checkpoints/trained_base_gpt2_wilt_0/        (plain HF model, safetensors)
          |
          |  model_great.sample(n_samples=len(train))
          v
  synth_data/wilt_GReaTgpt2_default_0.csv
          |
          v
  [ runFinetuneFeatureTarget.sh ] --> DPOFeatureAndTarget.py
          |
          |  reloads the SAME csv, re-splits, re-SMOTEs
          |  target_column = train.columns[-1]
          |  create_perturbed_dataset(...)  -> {prompt, chosen, rejected} triples
          v
  DPOPositiveTrainer (subclass of trl.DPOTrainer)
          |
          v
  checkpoints/dpo_model/     +     synth_data/wilt_GReaTDPOFeatureTarget_default_0.csv
```

**Note the two stages both re-load and re-split the CSV independently.** They use
the same `random_state` so the splits agree, but nothing enforces that. When you
add Adult, pre-baking a `SOURCE_LABEL` column (Phase 0) removes this fragility.

---

# PART B — FINDINGS

These are the answers to the seven exploration questions, with file:line references.

## B.1 Where preference pairs are constructed

**`DPOFeatureAndTarget.py:21`**

```python
def create_perturbed_dataset(df, target, p=0.1, shuffle=False, tau=1.0,
                             min_corr_threshold=0.1, Q=10, perturb_target_prob=0.5):
```

Called exactly once, at **`DPOFeatureAndTarget.py:406`**.

It loops over every row of `df` and, at **`:89`**, flips a coin:

```python
perturb_target_only = random.random() < perturb_target_prob
```

### Type I — target perturbation (`:91`–`:158`)

Perturbs **only the target column** (`target = train.columns[-1]`).

- If the target is `object` dtype **or** has ≤ 15 unique values → pick a different observed value uniformly.
- Else (numerical) → find the row's `pd.qcut` quantile bucket, pick a *different* bucket, draw a uniform value inside it.

Then, at **`:141`–`:142`**:

```python
target_idx  = df.columns.get_loc(target)
prompt_cols = df.columns[:target_idx]
prompt_str  = ", ".join([f"{col} is {row[col]}" for col in prompt_cols])
chosen_str   = f"{target} is {row[target]}"
rejected_str = f"{target} is {val}"
```

**This is important:** in Type I the completion is *exactly one cell*. That is
precisely the shape we want for the FD loss (see B.3 and Phase 4).

### Type II — correlation-based perturbation (`:165`–`:317`)

1. Build a mixed-type correlation matrix via `feature_correlation.create_combined_correlation_matrix(df)`.
2. Zero the diagonal, zero anything below `min_corr_threshold`, softmax `|corr| / tau` into a distribution over ordered column pairs `(i, j)`.
3. Sample one pair; sample a second with probability `p`.
4. Perturb the **right** column of each pair (`col_j`), same categorical/quantile logic as Type I.
5. Split the prompt at **`:269`/`:271`**:
   ```python
   min_perturbed_idx = min([min(i,j) for i,j in chosen_pairs]) + 1
   prompt_cols = df.columns[:min_perturbed_idx]
   ```
6. `chosen` / `rejected` = **all remaining columns**, serialized.

Both branches append at **`:321`**:

```python
data.append({"prompt": prompt_str, "chosen": chosen_str, "rejected": rejected_str})
```

and the result becomes a `datasets.Dataset`.

> ⚠️ Type II has two serious bugs on mixed-type data — see **C.2** and **C.3**.
> Roughly **48 % of Type II pairs are degenerate** (`chosen == rejected`).

## B.2 Serialization and column permutation

The format is always `"{column} is {value}"` joined by `", "`. It is implemented
**three separate times, and the three do not agree**:

### (a) Training-time — `be_great/great_dataset.py:51`

```python
def _getitem(self, key, decoded=True, **kwargs):
    row = self._data.fast_slice(key, 1)
    shuffle_idx = list(range(row.num_columns))
    random.shuffle(shuffle_idx)                     # <-- line 62
    shuffled_text = ", ".join(
        ["%s is %s" % (row.column_names[i], self._format_value(row.columns[i].to_pylist()[0]))
         for i in shuffle_idx])
    return self.tokenizer(shuffled_text, padding=True)
```

A **uniform random permutation, fresh for every row on every epoch**. There is no
notion of a conditioning order. `conditional_col` passed to `fit()` affects
*only* the sampling start distribution, never the training permutation.

**This is the function Phase 5 (topological ordering) must override.**

### (b) DPO-pair-time — inside `create_perturbed_dataset`

Builds its own strings, rounding floats to 4 decimal places. GReaT pretraining
uses `float_precision=None`, i.e. plain `str(value)` at full precision.
**The two stages therefore serialize the same number differently** (see C.8).

Also: the `shuffle` argument is misleading. It builds a shuffled column order,
then at **`:262`–`:269`** maps the indices *back* to original positions and
builds `prompt_cols` from `df.columns`. So shuffling changes **which pair gets
picked**, never the emitted column order. **Every DPO string is in original
column order.**

### (c) Sampling-time — `be_great/great.py:412` `_legacy_sample` (the default path)

```python
great_start = self._get_start_sampler(start_col, start_col_dist)
...
start_tokens = great_start.get_start_tokens(k)        # "class is <value>,"
tokens = self.model.generate(input_ids=start_tokens, max_length=..., do_sample=True,
                             temperature=temperature, pad_token_id=50256)
text_data = _convert_tokens_to_text(tokens, self.tokenizer)
df_gen    = _convert_text_to_tabular_data(text_data, self.columns)
```

**There is no column-order control at sampling time at all.** The model is given
a start column and free-runs the rest of the row; whatever order it emits is
whatever it learned. This is the single biggest structural obstacle to
"apply the ordering consistently at training and sampling" — see **Phase 5**.

`_guided_sample` (`great.py:245`) *does* force a column order, but:
- it joins cells with `"; "` instead of `", "` (mismatch with training),
- it detects categoricals via `col.startswith('cat_')`, a heuristic that is false for every real dataset,
- it calls `model.generate` once **per cell per row** (very slow).

It is effectively broken and is off by default. Do not build on it; Phase 2
writes a clean replacement (`fd_decoding.sample_stepwise`).

## B.3 Where the DPO loss is defined — TRL, not custom

**`DPOUtils.py:76`**

```python
class DPOPositiveTrainer(DPOTrainer):          # trl 0.13.0
    def __init__(self, *args, lambda_reg=0.1, **kwargs):
        super().__init__(*args, **kwargs)
        self.lambda_reg = lambda_reg
```

It overrides **only two methods**: `dpo_loss` (:81) and `training_step` (:95,
purely a debug wrapper that prints batch info on a tokenization crash). Everything
else — dataset tokenization, collation, log-prob computation — is stock TRL.

### The critical function: `trl/trainer/dpo_trainer.py:1069` `concatenated_forward`

```python
# Mask the prompt but not the completion for the loss
loss_mask = torch.cat(
    (torch.zeros_like(prompt_attention_mask), completion_attention_mask), dim=1)
...
per_token_logps = torch.gather(logits.log_softmax(-1), dim=2, index=labels.unsqueeze(2)).squeeze(2)
per_token_logps[~loss_mask] = 0
all_logps = per_token_logps.sum(-1)              # <-- UNNORMALIZED SUM
...
output["chosen_logps"]   = all_logps[:num_examples]
output["rejected_logps"] = all_logps[num_examples:]
```

**Read that twice. The loss mask *is* the completion attention mask.**

Consequences:

1. **To restrict the DPO log-prob to the changed cell, you do not need to touch
   the loss at all — you just put the cell in the `completion` field and
   everything before it in the `prompt` field.** This is the basis of the Phase 4
   design and the answer to your item 4.
2. `all_logps` is a **sum**, not a mean, so longer completions get more negative
   log-probs. That is the length bias.
3. `compute_ref_log_probs` also routes through `concatenated_forward`, so any
   override you write is automatically applied to the reference model too —
   including under `precompute_ref_log_probs=True`. This makes
   `concatenated_forward` the correct and safe place to add length normalization.

### Structural constraint: one chosen, one rejected

Three places hard-code the 1-positive/1-negative shape:

- `PreferenceCollator.torch_call` (:121) emits `chosen_input_ids` / `rejected_input_ids`
- `concatenated_inputs` (:813) stacks them into a `2·B` batch
- `concatenated_forward` (:1069) splits with `num_examples = batch["prompt_input_ids"].shape[0]`

**Answer to your explicit question: no, the existing loss code cannot accept
multiple negatives. It needs restructuring.** Options and costs in Phase 6.

## B.4 The DPO-Positive λ regularizer

**`DPOUtils.py:81`–`:93`**

```python
def dpo_loss(self, policy_chosen_logps, policy_rejected_logps,
             reference_chosen_logps, reference_rejected_logps):
    dpo_loss, chosen_rewards, rejected_rewards = super().dpo_loss(
        policy_chosen_logps, policy_rejected_logps,
        reference_chosen_logps, reference_rejected_logps)
    reg_term = self.lambda_reg * torch.relu(reference_chosen_logps - policy_chosen_logps)
    dpo_positive_loss = dpo_loss + reg_term
    return dpo_positive_loss, chosen_rewards, rejected_rewards
```

Penalises the policy for making the **chosen** sequence less likely than the
reference did. Per-example; TRL means over the batch afterwards in
`get_batch_loss_metrics` (:1210).

Two notes:
- The parameter names are TRL's **pre-0.12** names, but `super()` is called
  **positionally**, and TRL calls `dpo_loss` positionally too — so it binds
  correctly against 0.13's renamed signature (`chosen_logps, rejected_logps,
  ref_chosen_logps, ref_rejected_logps`). It works; it's just confusing to read.
- It operates on **sequence-summed** log-probs, so it inherits whatever length
  bias the main term has. Any normalization must be applied before this term,
  which is another reason to do it in `concatenated_forward`.

`--lambda_reg` defaults to `0.1` (`DPOFeatureAndTarget.py`, argparse).

## B.5 Evaluation, metrics, and parsing back into a DataFrame

**There is no evaluation module.** Nothing computes fidelity, utility, or any
other metric on the generated CSVs. The pipeline writes them and stops.

`DPOUtils.py:178 train_and_predict(...)` is a full downstream-utility harness
(XGBoost / decision tree / CatBoost / TabPFN + `GridSearchCV` + optimal-threshold
F1 + AUROC). **It is imported nowhere and called nowhere — dead code.** Phase 1
revives it rather than writing a new one.

### Parsing: `be_great/great_utils.py:82`

```python
def _convert_text_to_tabular_data(text, columns):
    for t in text:
        features = t.split(",")
        td = dict.fromkeys(columns, "placeholder")
        for f in features:
            values = f.strip().split(" is ")
            if values[0] in columns and td[values[0]] == "placeholder":
                try:    td[values[0]] = values[1]
                except IndexError: pass
        generated.append(td)
```

Split on `","`, then on `" is "`, **first occurrence of each column wins**,
unrecognised keys silently dropped, columns never emitted stay as the literal
string `"placeholder"`.

### The silent-drop problem

`_legacy_sample` (`great.py:475`–`:495`) then throws rows away:

```python
df_gen = df_gen[~(df_gen == "placeholder").any(axis=1)]   # incomplete rows
df_gen = df_gen.dropna(how="all")                          # empty rows
if drop_nan: df_gen = df_gen.dropna()
for i_num_cols in self.num_cols:                           # non-numeric in a numeric column
    coerced_series = pd.to_numeric(df_gen[i_num_cols], errors="coerce")
    df_gen = df_gen[coerced_series.notnull() | df_gen[i_num_cols].isna()]
```

…and then **loops, generating more, until `n_samples` survivors exist.**

**The malformed-row rate is therefore currently unmeasurable.** Your requirement
that malformed rows be "counted separately, never silently dropped" cannot be met
without instrumenting this function. Phase 1 does exactly that.

## B.6 Config and entrypoint structure

There is **no config system**. Configuration is bash variables in the `.sh`
scripts, passed as argparse flags. Example from `runPretrain.sh`:

```bash
LLM_NAME="gpt2"; DATA_PATH="csv/example/wilt.csv"; TEST_IDX=0
DURATION=50; BATCH_SIZE=64; CHECKPOINT_DIR="checkpoints"; N_AUG=1000
python3 pretrain.py --llm_name "$LLM_NAME" --data_path "$DATA_PATH" ...
```

Checkpoint path convention (used to hand off between stages):

```
{checkpoint_dir}/great{llm}_checkpoint_{dataset}_{test_idx}      # GReaT: config.json + model.pt
{checkpoint_dir}/trained_base_{llm}_{dataset}_{test_idx}         # plain HF model
{synth_data_dir}/{dataset}_GReaT{llm}_default_{test_idx}.csv     # stage-1 samples
{synth_data_dir}/{dataset}_GReaTDPOFeatureTarget_default_{idx}.csv  # stage-2 samples
```

`pyyaml` **is** installed, so YAML configs (Phase 1) need no new dependency.

## B.7 Dataset loading, specifically for Adult

**Adult is not present in this repo.** Only `csv/example/wilt.csv`.

Loading is completely generic in both stages:

```python
data = pd.read_csv(args.data_path)
if 'SOURCE_LABEL' in data.columns:
    train = data[data['SOURCE_LABEL']=='train'].drop(columns=['SOURCE_LABEL'])
    test  = data[data['SOURCE_LABEL']=='test' ].drop(columns=['SOURCE_LABEL'])
else:
    train, test = train_test_split(data, test_size=0.2, random_state=42)

target_column = train.columns[-1]     # DPOFeatureAndTarget.py only
cond_col      = train.columns[0]
```

So Adult drops in with **no dataset-specific code** — provided the CSV has the
target in the last column. But Type II perturbation breaks on it (see C.2, C.3),
because Adult is the first mixed-type dataset this code would ever have seen.

Network check: **`https://archive.ics.uci.edu` is reachable from this node**
(verified). Download once on the login node; compute nodes may be offline.

---

# PART C — BLOCKERS AND BUGS

Findings C.1–C.3 were **verified by executing the code**, not by reading it.

## C.1 `dython` is not installed — Stage 2 cannot run at all ⛔

`feature_correlation.py:3` does `from dython.nominal import theils_u`.

```
$ python -c "import dython"
ModuleNotFoundError: No module named 'dython'
```

The import in `create_perturbed_dataset` is **lazy** (it's inside the function
body at `:39`), so `import DPOFeatureAndTarget` succeeds and the crash only
happens once pair construction starts. **Conclusion: Stage 2 has never been run
in this environment.**

**Fix:** `pip install dython` (Phase 0).

## C.2 The correlation matrix is index-misaligned on mixed-type data ⛔

`feature_correlation.detect_column_types` returns `(continuous, categorical)`, and
`create_combined_correlation_matrix` indexes the matrix in the order
`continuous_columns + categorical_columns`.

But `create_perturbed_dataset` does:

```python
corr_matrix = create_combined_correlation_matrix(df)
abs_corr = np.abs(corr_matrix.values)      # <-- drops the index!
...
col_i = current_columns[i]                 # <-- interpreted as df.columns[i]
```

**Verified on an Adult-shaped frame (2000 rows):**

```
df.columns : ['age','workclass','fnlwgt','education','education-num','hours-per-week','income']
corr order : ['age','fnlwgt','hours-per-week','workclass','education','education-num','income']
ALIGNED?   : False

  index 1: df.columns='workclass'      corr_matrix row 'fnlwgt'
  index 3: df.columns='education'      corr_matrix row 'workclass'
  index 4: df.columns='education-num'  corr_matrix row 'education'
```

On `wilt.csv` it *happens* to align (5 continuous columns then 1 categorical
last), which is why this has never surfaced. **On Adult, Type II perturbs
essentially random column pairs — the correlation weighting is meaningless.**

**Fix (Phase 4, behind `--fix_type2`):** reindex before use —
`corr_matrix = corr_matrix.loc[df.columns, df.columns]`.

## C.3 ~48 % of Type II preference pairs are degenerate (`chosen == rejected`) ⛔

Pairs `(i, j)` are drawn in **both directions** (`for i ... for j ... if i != j`).
The code perturbs `col_j`, but splits the prompt at `min(i, j) + 1`.

**When `j < i`, the perturbed column falls inside the prompt** — and the prompt is
built from the *unperturbed* row. `chosen_cols = df.columns[j+1:]` then excludes
column `j` entirely, so `chosen` and `rejected` come out **byte-identical**.

**Verified on `wilt.csv`, 400 rows, `perturb_target_prob=0.0` (Type II only):**

```
total pairs           : 400
chosen == rejected    : 192  (48.0%)

example degenerate pair:
  prompt  : GLCM_Pan is 134.691964
  chosen  : Mean_G is 199.2857, Mean_R is 116.8571, Mean_NIR is 477.8571, SD_Plan is 22.4967, ...
  rejected: Mean_G is 199.2857, Mean_R is 116.8571, Mean_NIR is 477.8571, SD_Plan is 22.4967, ...
```

Those pairs contribute a constant `-logsigmoid(0) = log 2` with **zero gradient**
from the DPO term (the λ term still fires).

> Your working assumption — "the repo already enforces that the perturbed column
> appears after its conditioning context" — is what the code *intends*, but it
> only holds when `i < j`, i.e. about half the time.

**Fix (Phase 4, behind `--fix_type2`):** orient every sampled pair so the
perturbed column is the later one, i.e. split at `min(i,j)` where the perturbed
column is `max(i,j)`; or simply skip pairs where `j < i`.

## C.4 TRL 0.13 is structurally single-negative

See B.3. Multi-negative requires rewriting `PreferenceCollator`,
`concatenated_inputs`, and `concatenated_forward`. Cheap workaround ("expand"
mode) and full implementation are both specified in **Phase 6**.

## C.5 `tokenize_row` appends EOS to every completion

`trl/trainer/dpo_trainer.py:587`

```python
chosen_input_ids   = chosen_input_ids   + [tokenizer.eos_token_id]
rejected_input_ids = rejected_input_ids + [tokenizer.eos_token_id]
```

For a completion that is a **mid-row cell** (which is what Type III produces),
this teaches the model to **end the row right after the FD cell**. It is harmless
in the existing Type I path only because the target happens to be the last column.

**Fix (Phase 4):** override the static `tokenize_row` on `DPOPositiveTrainer`.
TRL calls it as `self.tokenize_row` (:472), so a subclass override *is* picked up
even though it's declared `@staticmethod`. Append the row separator `","` instead
of EOS when the cell is mid-row.

## C.6 Extra dataset columns are silently dropped

`trl/trainer/dpo_trainer.py:677`

```python
def _set_signature_columns_if_needed(self):
    if self._signature_columns is None:
        self._signature_columns = ["prompt_input_ids", "chosen_input_ids",
            "rejected_input_ids", "image_sizes", "ref_chosen_logps", "ref_rejected_logps"]
```

Any extra field you attach to the dataset (an FD id, a cell-span length, a
per-example weight) is **removed before collation** unless you override this.
Easy one-line subclass override; just remember it exists.

## C.7 `load_from_dir` is called as a no-op

`DPOFeatureAndTarget.py:398`

```python
great_model_before_rl.load_from_dir(args.checkpoint_path)   # returns a NEW object, discarded
```

`load_from_dir` is a `@classmethod` (`great.py:715`) that **returns** a fresh
instance. The return value is thrown away, so this line does nothing. It works
only because `:399`–`:401` immediately re-set `.model` from `base_model_path` and
re-derive the column info by hand. Harmless today, but do not copy this pattern.

## C.8 Serialization mismatch between stages

Pretraining serializes floats at full precision (`float_precision=None` →
`str(value)`); `create_perturbed_dataset` rounds to 4 decimal places. The DPO
stage is therefore scoring strings the model was never trained on. Matters most
for continuous columns; largely irrelevant for `education`/`education-num`, but
worth aligning.

## C.9 Dead / misleading arguments

- `--max_seq_len` is `required=True` in `DPOFeatureAndTarget.py:563` and **never used**. The script computes its own via `calculate_max_seq_len` at `:389`.
- `DPOConfig` (`:488`) never sets `max_length`, `max_prompt_length`, or `max_completion_length` — all default to `None`. Fine now; **must be set** once completions are cell-scoped and length normalization is on (Phase 6), or truncation will silently corrupt the token counts.
- `--model_type` exists but is unused (it was for the dead `train_and_predict`).

## C.10 Global RNG reseeding

`create_perturbed_dataset` calls `random.seed(42)` and `np.random.seed(42)` at
`:35`–`:36`, silently reseeding the **process-wide** RNG mid-run. Any
reproducibility scheme you build has to account for this. Prefer passing an
explicit `np.random.Generator` in new code.

## C.11 `runFinetuneFeatureTarget.sh` activates the wrong environment

It does `conda activate rluf`; the working environment on this machine is
`retabsyn`. It also does not `export HOME=/u/student/...`, which
`runPretrain.sh` needs on this cluster. **This script has never been run
successfully here.** Phase 0 fixes it.

---

# PART D — THE PHASED PLAN

## D.0 Global design rules

1. **Every change is gated behind a config flag.** With `--fd_config` absent, the
   pipeline must be **byte-identical** to today's behavior so the ReTabSyn
   baseline reproduces.
2. **Extend, don't fork.** Subclass `GReaT`, `GReaTDataset`, `GReaTTrainer`,
   `DPOPositiveTrainer`; add branches to `create_perturbed_dataset` rather than
   writing a second version.
3. **Every feature is independently toggleable** so each is its own ablation row.
4. **Beware RNG stream shifts.** "Set the probability to 0" is *not* the same as
   "don't run the code" — an extra `random.random()` call shifts every later draw.
   Gate on `if fd_set is None: <original code path>`.

### Phase ordering rationale

| Phase | Why here |
|---|---|
| 0 | Nothing runs on Adult until `dython` is installed and the data exists. |
| 1 | **Measurement only.** Gives the baseline violation number from the *unmodified* pipeline, exactly as you asked. |
| 2 | Constrained decoding is inference-only, so it costs nothing and sets the bar you must beat. |
| 3 | **SFT ablation early**, as you asked — if it matches DPO, stop and rethink. Also builds the cell-span primitive Phase 4 needs. |
| 4 | Type III + cell-scoped DPO — the core contribution. |
| 5 | Topological ordering — standalone ablation on top of anything. |
| 6 | Loss refinements (length norm, multi-negative) — only worth it once 4 works. |
| 7 | Hard-negative mining — flagged as later, per your instruction. |

---

## PHASE 0 — Enablement (no behavior change)

**Goal:** get Adult into the repo and make Stage 2 capable of running at all.

### 0.1 Install the missing dependency

```bash
export HOME=/u/student/2023/es23btech11010
source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh
conda activate retabsyn
pip install dython
python -c "from dython.nominal import theils_u; print('dython OK')"
```

Fixes **C.1**.

### 0.2 NEW FILE — `data/prepare_adult.py`

Downloads UCI Adult and writes three artifacts. Run **once, on the login node**
(compute nodes may lack network).

Responsibilities:

1. Fetch `https://archive.ics.uci.edu/static/public/2/adult.zip`; parse
   `adult.data` + `adult.test` with the standard 15 column names.
2. Strip whitespace from every string cell (UCI Adult has a leading space on every
   categorical value); strip the trailing `.` from test-set labels.
3. Drop rows with `?`. Move the target `income` to the **last column**
   (`DPOFeatureAndTarget.py` assumes `train.columns[-1]`).
4. Write `csv/adult/adult.csv` — full dataset, with a pre-baked `SOURCE_LABEL`
   column (`train`/`test`, stratified 80/20, `random_state=42`). Pre-baking means
   both stages use the *same* split without relying on matching `random_state`
   (see A.2).
5. Write `csv/adult/adult_2k.csv` — a **2000-row stratified subsample** for fast
   iteration, same `SOURCE_LABEL` scheme. This is your primary experimental file.
6. Write `csv/adult/adult_fd_stats.json`:
   ```json
   {
     "edu_to_edunum": {
       "determinant": ["education"],
       "dependent": "education-num",
       "mapping": {"Bachelors": 13, "HS-grad": 9, "11th": 7, "...": "..."},
       "confidence": 1.0,
       "train_support": {"Bachelors": 331, "HS-grad": 646, "11th": 43, "...": 0}
     }
   }
   ```
   `train_support` is the training-set frequency of each determinant value.
   **Phase 1 metric 3 (violation rate stratified by determinant frequency)
   depends on this file.**

Suggested column set for a first experiment (keeps sequences short, which matters
a lot for GPT-2's context and for speed) — **drop `fnlwgt`** (a survey weight,
useless and high-cardinality):

```
age, workclass, education, education-num, marital-status, occupation,
relationship, race, sex, hours-per-week, native-country, income
```

Add a `--columns` flag so you can switch to the full 15 later.

### 0.3 NEW FILES — `runPretrainAdult.sh`, `slurm/pretrain_adult.sbatch`

Copy `runPretrain.sh` / `slurm/pretrain.sbatch` and change:

```bash
DATA_PATH="csv/adult/adult_2k.csv"
TEST_IDX=0
DURATION=50           # epochs; 2k rows is small, this is cheap
BATCH_SIZE=32
N_AUG=0               # turn SMOTE OFF for FD work -- see the warning below
CHECKPOINT_DIR="checkpoints_adult"
SYNTH_DATA_DIR="synth_data_adult"
# keep --split_label (SOURCE_LABEL is pre-baked)
# DROP --shuffle_data or keep it; it only shuffles row order, harmless
```

> ⚠️ **Set `N_AUG=0`.** `smote.py` interpolates numeric columns inside categorical
> buckets. `education-num` is numeric, so SMOTE will happily produce
> `education=Bachelors, education-num=11.4` — **it manufactures FD violations in
> your training data.** If you later want SMOTE on, `smote.py` must be taught to
> treat FD-dependent columns as copy-from-donor, not interpolate. Note this as a
> known interaction; `N_AUG=0` sidesteps it entirely for now.

### 0.4 FIX — `runFinetuneFeatureTarget.sh`

Fixes **C.11**. Replace the env block at the top with the one that works
(copy lines 8–17 of `runPretrain.sh`):

```bash
export HOME=/u/student/2023/es23btech11010
source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh
conda deactivate 2>/dev/null || true
conda activate retabsyn
```

(The `command -v conda` check must come *after* the `source`, as it already does
in `runPretrain.sh`.)

### 0.5 EDIT — `.gitignore`

Add:
```
results/
csv/adult/
```

### ✅ Phase 0 validation

```bash
python data/prepare_adult.py
head -3 csv/adult/adult_2k.csv
python -c "import json;print(json.load(open('csv/adult/adult_fd_stats.json'))['edu_to_edunum']['mapping'])"

sbatch slurm/pretrain_adult.sbatch     # or: bash runPretrainAdult.sh
```

**Expected:** `checkpoints_adult/greatgpt2_checkpoint_adult_2k_0/` and
`synth_data_adult/adult_2k_GReaTgpt2_default_0.csv` exist and the CSV has the
right columns. **No FD code has been written yet.**

---

## PHASE 1 — Measurement only (get the baseline number) 🎯

**Goal: a violation rate and an invalid-probability-mass number from the
completely unmodified pipeline.** No training code is touched in this phase.

### 1.1 NEW FILE — `fd_spec.py` (the FD declaration layer)

```python
from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class FD:
    id: str                              # "edu_to_edunum"
    determinant: tuple[str, ...]         # ("education",)  -- tuple supports multi-column S
    dependent: str                       # "education-num"
    weight: float = 1.0                  # loss / sampling weight for this FD
    confidence: float = 1.0              # 1.0 = exact FD; <1.0 = approximate
    source: str = "manual"               # "manual" | "desbordante"
    mapping: dict | None = None          # {("Bachelors",): 13, ...}; None => derive from train

class FDSet:
    """Holds a list[FD] plus the DAG built from them."""
    def __init__(self, fds: list[FD]): ...

    def fit(self, df):
        """For every FD with mapping=None, derive it from `df` by majority vote.
        Records, per determinant key: the modal dependent value, the support
        (row count), and the empirical confidence (modal count / total count).
        Also records the OVERALL empirical confidence of the FD, so an
        approximate FD discovered by Desbordante is handled identically."""

    def violations(self, df, fd) -> pd.Series:
        """Boolean mask: True where df[fd.dependent] != mapping[df[fd.determinant]].
        Rows whose determinant key is UNSEEN are excluded and reported separately."""

    def canonicalize(self, value, column): ...   # see the warning below

    def sample_order(self, rng, p: float) -> list[str]:   # Phase 5 fills this in
        ...
```

> ⚠️ **`canonicalize` is not optional plumbing — get it right or every metric lies.**
> Generated values come back from `_convert_text_to_tabular_data` as **strings**,
> and `_legacy_sample` then casts `self.num_cols` to `float`. So the same true
> value can appear as `13`, `13.0`, `"13"`, `" 13"`, or `"13.0"`. Normalise both
> sides of every comparison through one function: strip, try `int` then `float`,
> fall back to the stripped string.

### 1.2 NEW FILE — `configs/adult_fd.yaml`

The single source of truth for every flag added in Phases 1–7.

```yaml
dataset: adult

fds:
  - id: edu_to_edunum
    determinant: [education]
    dependent: education-num
    weight: 1.0
    confidence: 1.0
    source: manual
    mapping: null          # null => derived from the train split by FDSet.fit()

# --- Phase 4 ---
sampling:
  type_proportions: {type1: 0.4, type2: 0.3, type3: 0.3}
  n_negatives: 1
  negative_source: marginal        # "marginal" | "model" (Phase 7)

# --- Phase 5 ---
ordering:
  enabled: false
  topo_prob: 0.0                   # p: probability a permutation is topological
  apply_at_sampling: false         # requires stepwise decoding -- see Phase 5

# --- Phase 6 ---
loss:
  cell_scoped: false
  length_normalize: false

# --- Phase 3 ---
sft:
  fd_loss_weight: 1.0              # 1.0 == plain continued pretraining (control)

# --- Phase 1 ---
eval:
  temperatures: [0.7, 0.8, 1.0]
  ipm_mode: exact                  # "exact" | "first_token"
  n_eval_rows: 2000
  frequency_buckets: [1, 10, 100, 1000]
```

**Why `mapping: null` matters for Desbordante.** Desbordante's FD discovery
returns only `(determinant_column_indices, dependent_column_index)` — it gives you
**no value mapping**. So the "derive the mapping from the training split" code
path is exactly what a Desbordante-discovered FD will need. Writing it now means
plugging Desbordante in later is a pure addition:

```python
# fd_discovery.py  (LATER -- not part of any phase below)
def discover_fds(df, max_lhs=2, min_confidence=0.99) -> list[FD]:
    """Wrap desbordante.fd.algorithms.*; convert column indices to names;
    return FD objects with source='desbordante' and mapping=None."""
```

Nothing downstream changes, because `FDSet.fit()` fills in the mapping and
`confidence` identically for both sources.

### 1.3 NEW FILE — `custom_begreat.py`

> **Naming note:** the original ReTabSyn `pretrain.py` imported
> `from custom_begreat import CustomGReaT`, and that file was missing from the
> upload (see `Markdowns/Handoff.md` §10–11). Putting our GReaT subclass here
> restores the slot the repo already expects instead of inventing a parallel one.

**Phase 1 needs only one thing from it: sampling instrumentation.**

```python
class FDGReaT(GReaT):
    def _legacy_sample(self, *args, return_stats=False, **kwargs):
        """Same as GReaT._legacy_sample, but tallies every discard reason."""
```

Implementation note: you cannot get the counts by wrapping the parent — the drops
happen inside its loop. **Copy `great.py:412`–`:540` into the subclass** and add a
counter around each filter:

```python
stats = {"generated_total": 0, "drop_placeholder": 0, "drop_all_nan": 0,
         "drop_nan_flag": 0, "drop_numeric_coercion": 0, "kept": 0, "batches": 0}
...
stats["generated_total"] += len(df_gen)
before = len(df_gen); df_gen = df_gen[~(df_gen == "placeholder").any(axis=1)]
stats["drop_placeholder"] += before - len(df_gen)
# ... same pattern for each subsequent filter ...
```

This is the **only** way to satisfy your "malformed rows counted separately,
never silently dropped" requirement, because of **B.5**.

`malformed_rate = 1 - kept / generated_total`.

Keep `return_stats=False` as the default so `FDGReaT` is a drop-in for `GReaT`.

### 1.4 NEW FILE — `fd_metrics.py` (your five metrics)

**Metric 1 — FD violation rate, per FD**

```python
def fd_violation_rate(df_gen, fdset, fd) -> dict:
    # returns {"violation_rate", "n_evaluated", "n_unseen_determinant", "n_unparseable"}
```
Percentage of **parseable** generated rows where the dependent value disagrees
with the mapping for that row's determinant. Rows whose determinant value never
appeared in training go into `n_unseen_determinant` — **they are not violations**,
they are a different failure mode, and conflating them will confuse your results.

**Metric 2 — Invalid probability mass (THE key metric)**

```python
def invalid_probability_mass(model, tokenizer, fdset, fd, contexts, mode="exact") -> dict:
```

Build a prompt with the determinant already stated, ending at the dependent:

```
"age is 39, workclass is State-gov, education is Bachelors, education-num is"
```

- **`mode="exact"` (primary).** For each candidate value `v` in `dom(A)`,
  teacher-force its token sequence and compute `log P(v | prompt)` — one batched
  forward pass over all candidates. Report **both**:
  - `IPM_raw = 1 - P(correct)` — mass anywhere else, *including strings outside `dom(A)`*. Moves when the model drifts off-domain.
  - `IPM_renorm = 1 - P(correct) / Σ_{v∈dom(A)} P(v)` — mass on the *wrong valid* values. Isolates the FD itself.

  Report both. They answer different questions and you will want both in the paper.

- **`mode="first_token"` (cheap sweep).** One forward pass; sum the next-token
  distribution over the first tokens of all incorrect values.
  ⚠️ **This is ambiguous when two valid values share a first token.** With GPT-2
  BPE, `" 9"` and `" 90"` would collide. **The function must detect first-token
  collisions in `dom(A)` and report them**, rather than quietly under-counting.

Draw `contexts` from **held-out real rows** so the determinant distribution
matches reality.

**Metric 3 — Violation rate by determinant frequency**

```python
def violation_by_determinant_frequency(df_gen, fdset, fd, train_support, buckets) -> dict:
```
Bucket determinant values by their training count using
`eval.frequency_buckets` (default `[1,10,100,1000]` → buckets `1–10`, `11–100`,
`101–1000`, `>1000`, plus `unseen`). Report violation rate **and** IPM per bucket.
`train_support` comes from `csv/adult/adult_fd_stats.json` (Phase 0).

**Metric 4 — Temperature sweep**

```python
def temperature_sweep(model, ..., temperatures=(0.7, 0.8, 1.0)) -> dict:
```
Runs metrics 1–3 and the malformed rate at each temperature.

**Metric 5 — Malformed / unparseable rate**

Consumes the `stats` dict from `FDGReaT._legacy_sample(return_stats=True)`.
Reported as its own top-level number, **never folded into the violation rate**.

### 1.5 NEW FILE — `evaluate_fd.py` (the evaluation CLI)

```bash
python evaluate_fd.py \
  --checkpoint      checkpoints_adult/greatgpt2_checkpoint_adult_2k_0 \
  --base_model_path checkpoints_adult/trained_base_gpt2_adult_2k_0 \
  --data_path       csv/adult/adult_2k.csv \
  --fd_config       configs/adult_fd.yaml \
  --run_id          phase1_baseline \
  --decode          legacy
```

What it does:
1. Load the checkpoint into `FDGReaT`. **Follow `DPOFeatureAndTarget.py:393`–`:401`
   for the correct loading incantation** — and note **C.7**: `load_from_dir` is a
   classmethod whose return value that code discards. Do it properly:
   ```python
   m = FDGReaT(llm=args.llm, max_length=max_seq_len)
   m.model = AutoModelForCausalLM.from_pretrained(args.base_model_path)
   m._update_column_information(train)
   m._update_conditional_information(train, cond_col)
   ```
2. Build `FDSet` from the YAML and `.fit(train)`.
3. For each temperature: sample with `return_stats=True`, run all five metrics.
4. **Fidelity:** per-column marginal TV distance (categorical) / KS statistic
   (continuous), plus pairwise-correlation delta (reuse
   `feature_correlation.create_combined_correlation_matrix`, but **remember C.2** —
   reindex it by `df.columns` before comparing).
5. **Downstream utility:** call `DPOUtils.train_and_predict` — the dead function
   from **B.5**. Train on synthetic, test on the real held-out split.
6. Write `results/{run_id}/metrics.json` **and** append a flat row to
   `results/all_runs.csv` so every phase is directly comparable.

### 1.6 EDIT — `DPOUtils.py`

One change: make `train_and_predict` **return** its metrics instead of only
printing them and appending to `model_performance_log.csv`. Add a
`return_metrics=False` kwarg so nothing existing changes.

### ✅ Phase 1 validation

```bash
python evaluate_fd.py --run_id phase1_baseline ...
cat results/phase1_baseline/metrics.json
```

**Expected output — this is your headline baseline:**

```
FD edu_to_edunum @ T=0.7
  violation_rate       : 0.XXX          <-- THE BASELINE NUMBER
  IPM_raw              : 0.XXX          <-- THE KEY METRIC
  IPM_renorm           : 0.XXX
  by frequency  >1000  : 0.XXX
                101-1k : 0.XXX
                11-100 : 0.XXX
                1-10   : 0.XXX
  unseen determinant   : N rows
  malformed_rate       : 0.XXX
fidelity / utility     : ...
```

**Nothing in the training path has been modified.** Commit here.

---

## PHASE 2 — Constrained-decoding baseline (inference only)

**Goal:** the "free" comparison you must beat. Zero violations by construction —
so you need to know its *cost*.

### 2.1 NEW FILE — `fd_decoding.py`

**One stepwise sampler, reused by three different things** (Phase 2's constrained
baseline, Phase 5's ordered sampling, and malformed-row counting). Build it once,
properly.

```python
def sample_stepwise(model, tokenizer, columns, n_samples,
                    fdset=None, order_sampler=None, constrain=False,
                    temperature=0.7, device="cuda", batch_size=32) -> (pd.DataFrame, dict):
    """Generate rows one CELL at a time.

    For each row:
      order = order_sampler() if order_sampler else random permutation of columns
      text = ""
      for col in order:
          prompt = text + f"{col} is"
          if constrain and fdset and col is an FD dependent
             and all its determinants already appear in `text`:
              -> mask logits to the allowed continuation set (prefix trie over
                 the tokenizations of the permitted value(s))
          else:
              -> free sampling until the "," separator or a token budget
          text += f" {value},"
    """
```

**Prefer logit masking over hard-writing the string.** Both produce the same
table, but masking also tells you how much probability the model itself had put
on the correct value — which feeds straight into `IPM` and gives you a "how much
work is the constraint doing?" number for free.

Implementation sketch for the mask: build a trie over
`tokenizer.encode(" " + str(v))` for every allowed `v`; at each step, allow only
the token ids that continue a live trie path; when a path terminates, also allow
the separator token.

Also fixes **B.5's** measurement gap: `sample_stepwise` knows exactly which cell
failed, so its `stats` dict is far more informative than `_legacy_sample`'s.

### 2.2 EDIT — `evaluate_fd.py`

Add `--decode {legacy,stepwise,stepwise_constrained}`.

### ✅ Phase 2 validation

```bash
python evaluate_fd.py --run_id phase2_constrained --decode stepwise_constrained ...
```

**Expected:** `violation_rate == 0.0` exactly. **Record these four numbers — they
are the grounds on which you must beat it:**

| Axis | What to record | Why constrained decoding loses |
|---|---|---|
| **Fidelity** | Marginal TVD of `education-num`, pairwise-corr delta | Forcing `A` leaves `S` untouched, so `A`'s marginal becomes the pushforward of `S`'s marginal — it can differ from the real one. |
| **Utility** | Downstream F1 / AUROC | Same distortion propagates. |
| **Wall-clock** | Seconds per 1000 rows | Per-cell `generate` calls; expect ~50–100× slower than batched `_legacy_sample`. |
| **Generality** | — | Needs the mapping **at inference time**; cannot handle an approximate FD (`confidence < 1`) without overwriting genuine exceptions; cannot fire if the determinant hasn't been emitted yet. |

Also record `stepwise` **unconstrained** as a control, so you can separate
"stepwise decoding changed things" from "the constraint changed things".

---

## PHASE 3 — SFT ablation (the early go/no-go you asked for)

**Goal:** answer *"is the preference machinery needed at all?"* before investing
in Phases 4–6. Plain supervised fine-tuning with upweighted loss on FD columns.

### 3.1 NEW FILE — `fd_serialize.py`

The shared primitive. **Phase 4 reuses this**, which is why it's built here.

```python
def serialize_row(row, order, tokenizer, float_precision=None):
    """Return (text, spans) where spans maps column -> (tok_start, tok_end)
    covering that column's VALUE tokens (not the 'colname is ' part)."""
```

Match `GReaTDataset._format_value` exactly (`great_dataset.py:32`) so training
strings are identical to what GReaT produces. **This also fixes C.8** if you route
both stages through it.

### 3.2 EDIT — `custom_begreat.py`

Add two classes:

```python
class FDGReaTDataset(GReaTDataset):
    """Adds a per-token weight vector: 1.0 everywhere, `fd_loss_weight` on the
    value-token spans of FD determinant+dependent columns."""
    def _getitem(self, key, decoded=True, **kwargs):
        # same as parent (great_dataset.py:51) but uses fd_serialize.serialize_row
        # and returns tokenized + {"token_weights": [...]}

class FDGReaTDataCollator(GReaTDataCollator):
    """Pads token_weights alongside input_ids."""

class FDGReaTTrainer(GReaTTrainer):
    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        weights = inputs.pop("token_weights")
        # weighted causal-LM cross-entropy: shift logits/labels by 1,
        # per-token CE * weights, divide by weights.sum()

class FDGReaT(GReaT):                   # extend the Phase-1 class
    def fit(self, data, ..., use_fd_dataset=False, fdset=None, fd_loss_weight=1.0):
        """Same as GReaT.fit (great.py:136) but swaps in FDGReaTDataset /
        FDGReaTDataCollator / FDGReaTTrainer when use_fd_dataset=True."""
```

`GReaTTrainer` already disables HF's unused-column removal
(`great_trainer.py:28`), so `token_weights` survives to the collator. Good —
no equivalent of **C.6** to fight here.

### 3.3 NEW FILE — `sft_fd.py`

An entrypoint mirroring `pretrain.py`'s argparse, but:
- starts from the **Phase 0 checkpoint** rather than raw GPT-2,
- no DPO, no preference pairs,
- `--fd_loss_weight` (from `sft.fd_loss_weight` in the YAML),
- saves to `checkpoints_adult/sft_fd_w{W}/`.

**Run `--fd_loss_weight 1.0` as a control.** That is "just train for more epochs"
with no FD signal. Without it you cannot tell whether an improvement came from
the upweighting or from the extra training.

### ✅ Phase 3 validation

```bash
python sft_fd.py --fd_loss_weight 1.0  --run_id phase3_sft_w1
python sft_fd.py --fd_loss_weight 5.0  --run_id phase3_sft_w5
python sft_fd.py --fd_loss_weight 20.0 --run_id phase3_sft_w20
python evaluate_fd.py --run_id phase3_sft_w5 ...
```

**🚦 DECISION POINT.** If SFT with upweighting matches what you expect from DPO on
`violation_rate` **and** `IPM`, **the preference machinery is not buying you
anything** — and you have learned that after ~3 days rather than ~3 weeks.
Re-scope before starting Phase 4.

---

## PHASE 4 — Type III perturbation + cell-scoped DPO (the core)

**Goal:** the FD preference pairs, and the answer to your item 4.

### 4.1 The item-4 answer, up front

> **Recommendation: restrict the log-prob span by *construction*, not by editing
> the loss.**

Because `loss_mask` in `concatenated_forward` **is** `completion_attention_mask`
(**B.3**), if you build the pair as:

```
prompt   = "age is 39, workclass is State-gov, education is Bachelors, education-num is"
chosen   = " 13"
rejected = " 9"
```

then TRL **already** sums log-probs over exactly the changed cell. **Zero
modification to the loss code.** It is also the shape the existing Type I branch
already uses (`DPOFeatureAndTarget.py:141`–`:158`), so it is not a new pattern.

The alternative — carrying a custom span mask into `concatenated_forward` — means
replicating ~140 lines of flush-left / roll / truncate / `num_logits_to_keep`
logic (`dpo_trainer.py:1106`–`:1170`) and keeping it in sync with TRL. **Strictly
worse. Do not do it.**

Two residual issues, both handled:
- **Length bias *inside* the value** (`" 13"` = 2 tokens, `" 9"` = 1 token). Log
  the token-length delta distribution here; fix in Phase 6 if it matters.
- **C.5, the EOS.** Handled in 4.4 below.

### 4.2 EDIT — `DPOFeatureAndTarget.py`: refactor `create_perturbed_dataset`

Keep the signature backward compatible; add keyword-only args:

```python
def create_perturbed_dataset(df, target, p=0.1, shuffle=False, tau=1.0,
                             min_corr_threshold=0.1, Q=10, perturb_target_prob=0.5,
                             *, fd_set=None, type_proportions=None,
                             n_negatives=1, fix_type2=False, rng=None):
```

**Step 1 — factor the existing branches out, bodies unchanged:**

- `_make_type1_pair(row, df, target, quantile_bounds, rng)` ← lines `:91`–`:158`
- `_make_type2_pair(row, df, pairs, pair_probs, quantile_bounds, p, shuffle, rng)` ← lines `:165`–`:317`

**Step 2 — replace the dispatch at `:89`.**

> ⚠️ **This is the RNG-stream trap from D.0 rule 4.** Do **not** write
> `if rng.random() < type_proportions["type1"]`. An extra draw shifts every
> subsequent random number and the baseline stops reproducing. Gate on the
> feature being off:

```python
if fd_set is None:
    perturb_target_only = random.random() < perturb_target_prob   # EXACT original line 89
    pairs_out = [_make_type1_pair(...)] if perturb_target_only else [_make_type2_pair(...)]
else:
    kind = rng.choice(["type1","type2","type3"], p=[props["type1"], props["type2"], props["type3"]])
    ...
```

**Step 3 — add the new branch:**

```python
def _make_type3_pairs(row, df, fd, fdset, n_negatives, rng, order_sampler=None):
    """chosen = the row's true dependent value; rejected = a WRONG value for this
    row's determinant, sampled from the dependent column's OBSERVED MARGINAL
    (so each negative is individually plausible, just wrong here)."""
```

Construction:

| Field | Content |
|---|---|
| permutation | sampled such that **all of `fd.determinant` precede `fd.dependent`**. (A local constraint here; Phase 5 generalises it to the whole DAG.) |
| `prompt` | every column up to `fd.dependent` in that permutation, ending with `"{dependent} is"` — **note: no trailing space**, the space belongs to the completion for GPT-2 BPE |
| `chosen` | `" 13"` |
| `rejected` | `" 9"` — drawn from `df[fd.dependent].value_counts(normalize=True)`, **excluding the correct value** |

For `n_negatives > 1`, sample without replacement and emit `n_negatives` dataset
rows sharing one `chosen` (see Phase 6, "expand" mode).

**Step 4 — fix Type II behind `--fix_type2` (default OFF).**

Both **C.2** and **C.3** live in `_make_type2_pair` and both specifically corrupt
Adult. Default off so the ReTabSyn baseline reproduces exactly; turning it on is
its own ablation row.

```python
if fix_type2:
    corr_matrix = corr_matrix.loc[df.columns, df.columns]     # C.2
    # C.3: orient each sampled pair so the perturbed column is the LATER one
    i, j = (i, j) if i < j else (j, i)
    to_perturb_col = current_columns[j]
    min_perturbed_idx = i + 1
```

Add an assertion in both fixed paths: `assert chosen_str != rejected_str`.

### 4.3 EDIT — `DPOFeatureAndTarget.py`: `main()` plumbing

- Add `--fd_config` (default `None`) and `--fix_type2` to the argparse block (`:540`+).
- Build `FDSet` from YAML, `.fit(train)`, pass into `create_perturbed_dataset` at `:406`.
- **Set the truncation limits on `DPOConfig` (`:488`)** — currently all `None`, see **C.9**:
  ```python
  training_args = DPOConfig(
      beta=args.beta, output_dir=args.output_dir, num_train_epochs=args.epochs,
      logging_steps=10, save_steps=100,
      max_prompt_length=512, max_completion_length=16, max_length=640,   # NEW
  )
  ```
  `max_completion_length` must comfortably exceed the longest tokenized value, or
  Phase 6's length normalization will divide by a truncated count.
- Fix **C.7** while you're in there (drop the no-op `load_from_dir` line or use
  the return value).
- Pass `fdset` down so the post-DPO `sample()` at `:519` can use `FDGReaT`.

### 4.4 EDIT — `DPOUtils.py`: `DPOPositiveTrainer`

Three small overrides. **Leave `dpo_loss` (and therefore the λ term) exactly as is.**

```python
class DPOPositiveTrainer(DPOTrainer):
    def __init__(self, *args, lambda_reg=0.1, cell_scoped=False,
                 length_normalize=False, **kwargs):
        self.cell_scoped = cell_scoped              # set BEFORE super().__init__ --
        self.length_normalize = length_normalize    # __init__ tokenizes the dataset!
        super().__init__(*args, **kwargs)
        self.lambda_reg = lambda_reg

    # --- fixes C.5 ---
    @staticmethod
    def tokenize_row(features, processing_class, max_prompt_length,
                     max_completion_length, add_special_tokens):
        """Identical to DPOTrainer.tokenize_row (dpo_trainer.py:544) EXCEPT that
        for a mid-row cell we append the row separator ',' instead of EOS."""

    # --- fixes C.6, needed once extra dataset fields are carried ---
    def _set_signature_columns_if_needed(self):
        super()._set_signature_columns_if_needed()
        self._signature_columns += ["is_mid_row", "fd_id"]
```

> ⚠️ **Ordering trap:** `DPOTrainer.__init__` tokenizes the whole dataset
> (`dpo_trainer.py:471`–`:485`) **during** `super().__init__()`. Any attribute
> `tokenize_row` depends on must be set on `self` **before** that call. Note
> also that `tokenize_row` is declared `@staticmethod` but invoked as
> `self.tokenize_row` (`:472`) — so a subclass override **is** picked up.

### 4.5 NEW FILE — `runFinetuneAdultFD.sh`

Copy the (now-fixed) `runFinetuneFeatureTarget.sh`; point at the Adult
checkpoints; add `--fd_config configs/adult_fd.yaml`.

### ✅ Phase 4 validation

**Check the pairs before training anything:**

```python
ds = create_perturbed_dataset(train, target, fd_set=fdset,
                              type_proportions={"type1":0,"type2":0,"type3":1.0})
for r in list(ds)[:3]: print(r)
assert not any(r["chosen"] == r["rejected"] for r in ds)     # guards against C.3
```

Then run, and compare against Phase 1 and Phase 3 in `results/all_runs.csv`.

**Expected:** `violation_rate` and `IPM` drop vs Phase 1; fidelity and downstream
utility **do not regress**. Also confirm the baseline still reproduces:

```bash
# no --fd_config => must match the pre-Phase-4 numbers exactly
python DPOFeatureAndTarget.py ... --run_id phase4_baseline_check
```

---

## PHASE 5 — Topological column ordering (standalone ablation)

**Goal:** determinants always precede dependents in the serialized row.
Independently toggleable, so it runs as a clean ablation on top of anything.

### 5.1 EDIT — `fd_spec.py`: build the DAG

- Nodes = columns. Edge `determinant → dependent` for every FD (one edge per
  determinant column, for multi-column `S`).
- **Cycles** (e.g. `A→B` and `B→A`, common with equivalent/redundant columns, and
  common in Desbordante output): condense **strongly connected components** with
  **Tarjan's algorithm** (~40 lines, iterative; **no new dependency needed** —
  don't add `networkx` for this). Topologically sort the condensation; emit each
  SCC's members **contiguously, in random internal order**.
- Columns not in any FD are free — interleave them randomly among the constrained
  ones (a random linear extension, not "constrained columns first").

```python
def sample_order(self, rng, p: float) -> list[str]:
    """With prob (1-p): uniform random permutation (identical to GReaT today).
    With prob p:       a uniformly-random topological order of the condensation."""
```

⚠️ Again the RNG trap: when `p == 0.0`, **return the uniform permutation without
drawing the extra coin**, so `ordering.enabled: false` is bit-identical to today.

### 5.2 Apply it in three places

| Where | File / function | How |
|---|---|---|
| **Training** | `custom_begreat.py` → `FDGReaTDataset._getitem` | Replace `random.shuffle(shuffle_idx)` (`great_dataset.py:62`) with `fdset.sample_order(rng, p)`. This is why `FDGReaT.fit` exists. |
| **DPO pairs** | `DPOFeatureAndTarget._make_type3_pairs` (+ Type I/II prompt builders) | Draw the permutation from the same `sample_order`. |
| **Sampling** | see the warning below | ⚠️ |

### 5.3 ⚠️ Sampling is where the code fights you — know this before you start

**`_legacy_sample` free-runs. You cannot impose a permutation on it.** It emits a
start column and lets the model generate the rest (**B.2c**). Two honest options:

- **(a) `apply_at_sampling: false`** — restrict the *start column* to a
  topological source and rely on training to have shaped the order distribution.
  Cheap, keeps batched generation, **only partial**.
- **(b) `apply_at_sampling: true`** — use `fd_decoding.sample_stepwise` with
  `order_sampler=fdset.sample_order`. Genuinely enforces the order, but is much
  slower (per-cell `generate`).

Implement both. **`evaluate_fd.py` must record which was used in
`metrics.json`.** Do not let a run claim "ordering applied consistently at
training and sampling" while it used `_legacy_sample` — that would be false, and
it is exactly the kind of thing that survives into a paper.

### ✅ Phase 5 validation

Run **ordering only, Type III off** (`type_proportions: {type1:0.4, type2:0.6,
type3:0.0}`, `ordering.enabled: true`). This isolates how much of the gain is
just curriculum/ordering rather than the preference signal.

```bash
python evaluate_fd.py --run_id phase5_ordering_only ...
python evaluate_fd.py --run_id phase5_ordering_plus_type3 ...
```

---

## PHASE 6 — Loss refinements

### 6.1 Length normalization — 6 lines

**EDIT `DPOUtils.py`**, add to `DPOPositiveTrainer`:

```python
def concatenated_forward(self, model, batch):
    out = super().concatenated_forward(model, batch)
    if self.length_normalize:
        out["chosen_logps"]   = out["chosen_logps"]   / batch["chosen_attention_mask"].sum(-1)
        out["rejected_logps"] = out["rejected_logps"] / batch["rejected_attention_mask"].sum(-1)
    return out
```

Why this is the right hook: `compute_ref_log_probs` (`dpo_trainer.py:801`) also
calls `concatenated_forward`, so the **reference model is normalized identically**
— including under `precompute_ref_log_probs=True`. And it happens **before**
`dpo_loss`, so the λ term (**B.4**) also sees normalized values, which is the
consistent choice since it compares policy against reference.

> ⛔ **Do NOT use `loss_type="ipo"` to get normalization.** It does divide by
> `loss_mask.sum(-1)` (`dpo_trainer.py:1197`), but it *also* swaps the objective
> to a squared hinge. You would silently change what you are measuring and muddy
> the λ term's meaning.

Two things to write in the run notes:
- Normalizing rescales the **effective β by ~1/len** (β_eff ≈ β/2 for two-token
  values). **β needs re-tuning**; a fixed `beta=0.1` is no longer comparable
  across the normalized/unnormalized ablation.
- `max_completion_length` must be generous (set in 4.3) or the mask count
  under-counts a truncated value.

### 6.2 Multiple negatives

**Direct answer to your question: the existing loss cannot take them. TRL 0.13 is
structurally single-negative (C.4).** Two implementations:

**Mode `expand` — ship this first (available from Phase 4, zero loss changes).**

Emit `k` dataset rows sharing one `chosen`, each with a different `rejected`.

- ✅ **Zero changes to the loss code.** Works today.
- ⚠️ Not a true listwise objective; the `chosen` receives `k×` gradient weight.
- ⚠️ The chosen's log-prob is recomputed `k` times (wasteful, but correct).

**Mode `listwise` — only if `expand` plateaus.**

A `ListwiseDPOPositiveTrainer` requiring **all four** of:
1. a collator producing `rejected_input_ids` of shape `[B, k, L]`,
2. a `concatenated_inputs` stacking `(1+k)·B`,
3. a `concatenated_forward` splitting `[:B]` / `[B:]` → `[B, k]`,
4. a loss that becomes `−log softmax` over `{chosen, rej₁…rej_k}` of `β·logratio`.

**Budget this honestly: ~200 lines mirroring TRL's internals, and it will need
re-checking on any TRL upgrade.** Do not start it until `expand` has demonstrably
stopped helping.

### ✅ Phase 6 validation

Ablate the grid `cell_scoped × length_normalize × n_negatives ∈ {1, 4, 8}`, with
β re-tuned per normalization setting.

---

## PHASE 7 — Hard-negative mining (design now, build later)

**Flagged as a later step, per your instruction.** Design the hook now so nothing
in Phases 4–6 blocks it.

- `create_perturbed_dataset` already takes `negative_source: {"marginal","model"}`.
- Add `RegenerateNegativesCallback(TrainerCallback)`: on `on_epoch_end`, sample
  from the **current policy** via `fd_decoding.sample_stepwise`, collect rows
  where the model **actually violates** the FD, and rebuild the Type III negatives
  from those real errors.

**The structural obstacle, and why this is last:** TRL tokenizes the entire
dataset **once, inside `__init__`** (`dpo_trainer.py:471`–`:485`). Regenerating
mid-training means re-running `tokenize_row`, rebuilding the dataloader, and
**invalidating any precomputed reference log-probs** (`precompute_ref_log_probs`
must be `False`, or the cache must be cleared). Not hard — but it is real work
layered on top of everything else, so it goes last.

---

# PART E — REFERENCE

## E.1 File-by-file summary

### New files

| File | Phase | Purpose |
|---|---|---|
| `data/prepare_adult.py` | 0 | Download Adult, subsample to 2k, emit FD stats JSON |
| `runPretrainAdult.sh`, `slurm/pretrain_adult.sbatch` | 0 | Adult pretraining entrypoints |
| `fd_spec.py` | 1, 5 | `FD` dataclass, `FDSet`, mapping derivation, canonicalization, DAG + Tarjan SCC + `sample_order` |
| `configs/adult_fd.yaml` | 1 | Single source of truth for every FD flag |
| `custom_begreat.py` | 1, 3, 5 | `FDGReaT`, `FDGReaTDataset`, `FDGReaTDataCollator`, `FDGReaTTrainer` |
| `fd_metrics.py` | 1 | The five metrics |
| `evaluate_fd.py` | 1 | Evaluation CLI; writes `results/` |
| `fd_decoding.py` | 2 | `sample_stepwise` (+ constrained logit masking) |
| `fd_serialize.py` | 3 | Row → text + per-column token spans |
| `sft_fd.py` | 3 | SFT ablation entrypoint |
| `runFinetuneAdultFD.sh` | 4 | Adult DPO entrypoint |
| `fd_discovery.py` | later | Desbordante wrapper → `list[FD]` |

### Modified files

| File | Phase | Change |
|---|---|---|
| `DPOFeatureAndTarget.py` | 4 | Split `create_perturbed_dataset` into `_make_type{1,2,3}`; add `--fd_config`, `--fix_type2`; set `DPOConfig` length limits (C.9); fix C.2/C.3/C.7 |
| `DPOUtils.py` | 1, 4, 6 | `train_and_predict(return_metrics=True)`; `DPOPositiveTrainer` gains `tokenize_row` (C.5), `_set_signature_columns_if_needed` (C.6), `concatenated_forward` (length norm). **`dpo_loss` / λ term untouched.** |
| `pretrain.py` | 3, 5 | Optional `FDGReaT` swap behind `--fd_config` |
| `runFinetuneFeatureTarget.sh` | 0 | Fix conda env + `HOME` (C.11) |
| `.gitignore` | 0 | Add `results/`, `csv/adult/` |
| environment | 0 | `pip install dython` (C.1) |

## E.2 Ablation table

Figures at **T=0.7**. Violation rate is pooled across that dataset's FDs; IPM is
their mean. Utility is F1 for a classification target, and is blank for
university, whose target is numeric (RMSE 39.9 both before and after).

### Phase 1 — measured

| Dataset | run_id | Type III | Violation ↓ | IPM ↓ | Malformed | Fidelity | Utility F1 |
|---|---|---|---|---|---|---|---|
| adult | `phase1_baseline` | ✗ | 0.015% | 0.00008 | 0.42% | 0.0881 | 0.606 |
| adult | `phase1_baseline_after_dpo` | ✓ | 0.015% | **0.00003** | **0.18%** | 0.1076 | **0.464** |
| university | `phase1_baseline` | ✗ | 0.085% | 0.17517 | 0.44% | 0.0941 | — |
| university | `phase1_baseline_after_dpo` | ✓ | 0.148% | 0.19178 | **84.38%** | 0.1574 | — |
| business_licenses | `phase1_baseline` | ✗ | 34.13% | 0.53106 | 0.61% | 0.1186 | 0.957 |
| business_licenses | `phase1_baseline_after_dpo` | ✓ | 35.64% | 0.55251 | **13.01%** | 0.1346 | 0.957 |

Reading it: **no dataset improved on violation rate.** IPM improved only on
adult, the dataset with no headroom, and got worse on the other two. Malformed
rate rose everywhere except adult, catastrophically on university. Fidelity
worsened on all three. Adult lost 25% of downstream F1.

The malformed column tracks row width: 12 columns → improved, 19 columns → 84%.
That is the strongest signal for what Phase 2 should change.

### Later phases — to fill in

| run_id | Type III | Ordering | Cell-scoped | Len-norm | k negs | Violation ↓ | IPM ↓ | Fidelity | Utility | Malformed |
|---|---|---|---|---|---|---|---|---|---|---|
| `phase2_type3_10pct` | ✓ 10% | ✗ | ✓ | ✗ | 1 | | | | | |
| `phase2_type3_scaled` | ✓ scaled | ✗ | ✓ | ✗ | 1 | | | | | |
| `phase3_constrained_decode` | — | — | — | — | — | **0.000** | — | | | |
| `phase3_stepwise_free` | — | — | — | — | — | | | | | |
| `phase4_sft_w1` (control) | ✗ | ✗ | — | — | — | | | | | |
| `phase4_sft_w5` | ✗ | ✗ | — | — | — | | | | | |
| `phase5_ordering_only` | ✗ | ✓ | ✗ | ✗ | 1 | | | | | |
| `phase6_lennorm` | ✓ | ✓ | ✓ | ✓ | 1 | | | | | |
| `phase6_k4` | ✓ | ✓ | ✓ | ✓ | 4 | | | | | |

## E.3 Two decisions to make before extending the DPO recipe

*(written when Type III was still called Phase 4; both decisions remain open)*

1. **Should `--fix_type2` default to ON for your own runs** once the Phase-1
   baseline is recorded? C.2 and C.3 mean Type II on Adult is close to noise. My
   recommendation: record the baseline with it OFF (for reproducing ReTabSyn),
   then turn it ON for every subsequent run and keep the OFF run as an ablation
   row.

2. **Should Type III prompts use random permutations while Type I/II keep
   original column order?** Type I/II use original order (**B.2b**), which is a
   distribution mismatch with GReaT pretraining (random permutations, **B.2a**).
   That mismatch exists in the current code and Type III would inherit it if you
   match. My recommendation: use random (constrained) permutations for Type III
   and note the inconsistency — but be aware it makes Type I/II/III not strictly
   comparable until you fix Type I/II too.

## E.4 Known interactions to keep in mind

- **SMOTE manufactures FD violations.** `smote.py` interpolates numeric columns,
  and `education-num` is numeric → `Bachelors, education-num=11.4`. Keep
  `N_AUG=0` (Phase 0.3), or teach `smote.py` to copy FD-dependent columns from the
  donor row rather than interpolate.
- **The two stages re-split independently** (A.2). Pre-baked `SOURCE_LABEL`
  removes this; do not remove that column.
- **Global RNG reseeding** (C.10) at `create_perturbed_dataset:35`.
- **`_guided_sample` is broken** (B.2c) — never enable `--guided_sampling`.
- **TRL upgrades will break the subclass overrides.** `concatenated_forward`,
  `tokenize_row`, and `_set_signature_columns_if_needed` are all internal APIs.
  **Pin `trl==0.13.0`** and record it.

## E.5 Reproducing the three verified findings

The probe scripts used to confirm C.1–C.3 stub out `dython` so they run before
Phase 0. To re-verify C.3:

```python
import sys, types, pandas as pd
sys.path.insert(0, "/u/student/2023/es23btech11010/ReTabSyn")
m = types.ModuleType("dython"); n = types.ModuleType("dython.nominal")
n.theils_u = lambda x, y: 0.5; m.nominal = n
sys.modules["dython"] = m; sys.modules["dython.nominal"] = n
for mod in ["seaborn", "matplotlib", "matplotlib.pyplot"]:
    try: __import__(mod)
    except ImportError: sys.modules[mod] = types.ModuleType(mod)

from DPOFeatureAndTarget import create_perturbed_dataset
df = pd.read_csv("csv/example/wilt.csv").head(400)
ds = create_perturbed_dataset(df, df.columns[-1], p=0.1, shuffle=False,
                              perturb_target_prob=0.0)          # Type II only
same = sum(1 for r in ds if r["chosen"] == r["rejected"])
print(f"{same}/{len(ds)} degenerate ({100*same/len(ds):.1f}%)")   # -> 192/400 (48.0%)
```

(After Phase 0 installs `dython`, drop the stub.)
