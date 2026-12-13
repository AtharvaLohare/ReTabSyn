# ReTabSyn: association-rule calibration experiment

Branch: `exp/ar-mining`. You are implementing a research experiment whose design is finished.
Do not restart the research, redo the repository audit, or change the method. Implement, test, run, report.

## Read first, in this order
1. `docs/ar/status.md`: where things stand, what is and is not verified, open questions, decision log.
2. `docs/ar/roadmap.md`: build phases B0–B5, BD (add a dataset), the user's batch runs, and R (report), with their completion criteria. Work only on the phase your current prompt names.
3. `docs/ar/protocol.md`: exact procedures. Its settings table (§1, IDs S01–S82) is the single source of truth for every setting; §13 gives the generic rules for all datasets.
4. `docs/ar/datasets.md`: the dataset card format, and each dataset's facts and open decisions.
5. `docs/ar/research_spec.md`: objective, hypotheses, method and its math. Read the parts your task touches.
6. Repository and cluster facts: `markdowns/main_repo_audit.md` (git-ignored, read-only). Use it; do not redo it.

## Research integrity (non-negotiable)
- Never fabricate, estimate or "fill in" a number. Every number you report comes from a file you produced; cite its path.
- A run has succeeded only if all four hold: `DONE` exists, `manifest.json` exists, the expected outputs exist with the expected row counts, and the log has no error or traceback. Check all four before saying a run succeeded.
- Label every number:
  - ACTUAL: a real GReaT/ReTabSyn run on the cluster.
  - REFERENCE: computed in the Claude web sandbox before the handoff.
  - TOY, STAND-IN, SMOKE: the toy simulation, the stand-in generator, smoke tests.
  - PLANNED, NOT RUN.
  Never present REFERENCE, TOY, STAND-IN or SMOKE numbers as model results.
- Settings with status DECIDED, DEFAULT or CONFIRMED in `protocol.md` §1 are binding. DEFAULT means "recommended after the audit, awaiting the user's confirmation in Prompt 1". Never change a binding setting silently: stop, ask, and record the outcome in the decision log (`status.md` §7). NOT SPECIFIED settings are decided with the user when they are reached.
- The test split may be read only by data preparation (which creates it) and by `assoc/score.py`. Rule selection, targets, tuning and pair building never read it. Tuning never uses held-out rules either. The profiler's whole-file pass is limited to per-column value counts (`protocol.md` §13 G5).
- Gate thresholds are fixed before results (tag `phase1-prereg-<dataset>`). Never change a threshold after seeing results, and never change one for a particular dataset.
- **Gates are checks, not deciders** (the user, 2026-10-28). Every stage (A, B, C, D) runs on every dataset whatever Gate 1, Gate 2, the lever check or the go/no-go says; each verdict is computed as before and reported in one line beside the results ("Gate 2: STOP (B parse 6.8% > 5%) -- noted, not blocking"). Never stop, refuse or ask because a gate failed or narrowly missed, and never present results as having passed a gate they failed.

## Generality: one codebase, every dataset
- `assoc/` and `slurm/ar/` contain no dataset names, column names, values or counts. Everything dataset-specific comes from the dataset card `configs/ar/datasets/<name>.yaml` (`datasets.md` §1). Every entry point takes `--dataset <name>`.
- The code supports binary, multiclass and regression targets (`protocol.md` §7.3).
- Adult is the reference dataset. Its REFERENCE checks (`protocol.md` §4.8 and §13 G5, `status.md` §2.1) prove the generic code; they must pass after every change.
- Outputs are per dataset: `runs/<name>/`, `results/ar/<name>/`, `docs/ar/<name>/`.
- A dataset is run only after its card is CONFIRMED and committed. CONFIRMED card values are binding settings. DRAFT cards are for profiling and smoke tests only.
- The code supports exactly the card fields in `datasets.md` §1. A dataset that needs a new field is a stop-and-ask: a new field changes the protocol.
- Adult is built and checked first. The other chosen datasets get CONFIRMED cards in Prompt 3 (later ones in Prompt 7).

## Protect the baseline
- "Vanilla" = `main` at `59f4898`. Do not change the behaviour of `pretrain.py`, `DPOFeatureAndTarget.py`, `DPOUtils.py`, `feature_correlation.py` or `smote.py`.
- The only allowed edits to those files are the CLI flags in `protocol.md` §5.2. Each defaults to today's behaviour: with the flag absent, the code passes exactly the same arguments as before.
- Never fix the known vanilla quirks (`status.md` §4.3). Baseline B keeps them.
- Where new code goes:
  - `assoc/`: package and command-line entry points;
  - `slurm/ar/`: job scripts;
  - `configs/ar/`: run configs; `configs/ar/datasets/`: dataset cards;
  - `tests/`: pytest;
  - `results/ar/`: small committed outputs.
- `reference/ar/` is read-only provenance. Never import it from `assoc/`. Tests may import it to check equivalence.

## Reproducibility
- Every entry point:
  - seeds Python, NumPy and torch;
  - writes `manifest.json` (fields in `protocol.md` §2.3);
  - writes `DONE` last.
- One folder per run, under `runs/` (git-ignored). A folder with `DONE` is never recomputed. A folder without `DONE` is deleted before a retry.
- Commit code, configs, tests, rule sets, small result tables, plots and docs. Never commit data, checkpoints or samples.
- Environment: conda env `retabsyn_ar`, with exact versions in `env/requirements.lock.txt`. Install or upgrade nothing else without asking.

## Autonomy
Do without asking:
- write, test and debug code;
- run CPU work (as `cpu_task` jobs, not on the login node);
- submit and monitor the SLURM jobs the current roadmap phase lists (1 GPU each, inside the approved run matrix);
- resubmit a failed task once, after fixing an ordinary cause;
- score, plot, commit, and update `status.md`.

Stop and ask only when:
- a binding setting or a CONFIRMED card value would have to change, or a NOT SPECIFIED setting or an open card decision must be settled to continue;
- a step that `roadmap.md` marks "wait for the user" (a gate verdict is never one: gates are notes, see above);
- a task fails twice for the same reason, or the fix would change vanilla behaviour, the environment or the method;
- an action is destructive or outside the plan: deleting anything you did not create, rewriting git history, extra GPUs, runs outside the matrix, new packages.

When blocked (job queue, node down, missing approval), say what is blocked and continue with independent work: first the current phase, then the next phase's CPU-side work.

**Build, then batch.** Prompts 1–6 build and test everything, including the Phase-2 code. During the build, run only tests, checks and `--smoke` pipelines. Full experiments (`run_phase1.sh` / `run_phase2.sh` without `--smoke`) are launched by the user from `docs/ar/RUNBOOK.md`; launch them yourself only if the user asks. Phase 2 runs whatever Gate 2 says; its verdict is a note beside the results (2026-10-28).

## Working style
- Small, verifiable steps. After each one: run the tests, then commit with a clear message.
- Make the smallest change that meets the protocol. No speculative abstractions, options or APIs.
- If the docs are ambiguous or disagree with the code, check the code and the audit first. If anything research-relevant is still unclear, ask; do not guess.
- End every session by updating `docs/ar/status.md`:
  - what changed;
  - what was verified, with artifact paths;
  - what comes next.

  Then commit.

## Cluster
- Rules since the 2026-12-03 maintenance (`HPC Manual.pdf`; `docs/ar/RUNBOOK.md` §0):
  - GPU jobs: partition `dgxv100`, node `dgx-v100-01` (16 x V100 32 GB). CPU-only jobs: partition `p100-standalone` with `--gres=gpu:0`; CPU jobs are not allowed on the GPU nodes.
  - Every job states `--ntasks`/`--cpus-per-task`, `--mem`, `--gres=gpu:N` and `--time`.
  - At most two jobs per user (one running, one pending). The launchers queue steps in `runs/_chain/` and submit one at a time; each job submits the next on success and halts the chain on failure (`slurm/ar/chain.sh status|resume`).
  - No computation on the login node: only the launchers and `chain.sh` run there. Tests, checks, scoring and tables go through `slurm/ar/cpu_task.sbatch`.
  - A job sees only its own GPU. `/share/apps/anaconda3` is gone; `common.sh` falls back to putting the env's `bin/` on `PATH`.
- Job scripts source `slurm/ar/common.sh`. It activates `retabsyn_ar`, sets `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`, and holds the repo paths.
- Home is a 200 GB NFS volume with no scratch space. Keep `runs/` small: DPO checkpoints off, no extra copies of models.
