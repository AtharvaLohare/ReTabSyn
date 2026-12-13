# Runbook: running the experiments

Everything is built and smoke-tested (roadmap B5). This file is how **you** run
the real experiments. Each phase is one command per dataset; the pipeline
queues every SLURM job in the right order (one job at a time, §3) and refuses
to start if a precondition does not hold.

Nothing here interprets a result. Phase 1 ends by writing a Gate 2 verdict and
Phase 2 ends by writing a go/no-go verdict; both then stop and wait for you.

- Settings and procedures: `protocol.md` (§1 is the single source of truth).
- Evidence and the decision log: `status.md`.
- After the runs: send the paths in §8 to Claude Code with Prompt 8.

## 0. Before the first run

```bash
cd /u/student/2023/es23btech11010/ReTabSyn        # always the repository root
git status --short                                # expect a clean tree
git log --oneline -1                              # the commit every manifest records
squeue -u $USER                                   # at most 2 jobs of yours at a time
slurm/ar/chain.sh status                          # is a chain already queued or halted?
```

- **Cluster rules since the 2026-12-03 maintenance** (`HPC Manual.pdf` at the
  repository root):
  - **No computation on the login node.** Only `run_phase1.sh`/`run_phase2.sh`
    (they read the card, print the plan and queue jobs, in seconds) and
    `slurm/ar/chain.sh` belong there. Anything else (pytest, `assoc.b5_checks`,
    a results table) goes through `slurm/ar/cpu_task.sbatch` (§3).
  - **At most two jobs per user**, one running and one pending. The launchers
    therefore never submit the whole chain at once: they put every step in a
    one-at-a-time queue (`runs/_chain/`), submit the first step, and each step
    submits the next when it exits 0 (§3).
  - Every job must state `--ntasks`/`--cpus-per-task`, `--mem`, `--gres=gpu:N`
    (`gpu:0` for CPU-only) and `--time`; every script in `slurm/ar/` does.
  - GPU jobs run on partition `dgxv100` (node `dgx-v100-01`, 16 x V100 32 GB);
    CPU-only jobs run on `p100-standalone` (`cse-node010`-`012`), because CPU
    jobs are not allowed on the GPU nodes. Walltime limits: `dgxv100` 120 h
    GPU, `p100-standalone` 120 h CPU; no step here asks for more than 10 h.
- The conda environment is handled by the job scripts (`slurm/ar/common.sh`
  activates `retabsyn_ar` by prefix and sets the offline flags). You do not need
  to activate anything. `/share/apps/anaconda3` no longer exists on any node;
  `common.sh` then puts the environment's `bin/` first on `PATH` itself.
- **Two recorded deviations from vanilla are always on** (protocol §5.2, `status.md` §4.3):
  every B command passes `--allow_degenerate_perturbation`, without which the pair
  builder raises on Adult, and B runs per-device batch 16 with
  `--gradient_accumulation_steps 4` (since 2026-10-26, `status.md` §2.14; first
  32 x 2), keeping S34's effective batch at 64 while cutting the peak memory. B
  also passes `--join_with_separator` (Q16, §2.12-§2.13). Both appear in every B command line and every B
  manifest, and neither changes a threshold or a setting.
- **GPU isolation.** Since the maintenance a job sees only its own GPU
  (`CUDA_VISIBLE_DEVICES=0`, one device). Every GPU job still checks its device
  first and exits with code 75 and the message "the GPU SLURM assigned ... has
  only N MiB free" instead of failing inside torch. If you see that, nothing was
  trained: the chain halts there, and `slurm/ar/chain.sh resume` retries it.

## 1. Phase 1, per dataset

```bash
./slurm/ar/run_phase1.sh --dataset <name> [--seeds 0 1 2] [--smoke] [--dry-run]
```

**Recommended order.** Adult seed 0 first — it is also the timing run — then
Adult seeds 1 and 2, then any other runnable dataset:

```bash
./slurm/ar/run_phase1.sh --dataset adult --seeds 0 --dry-run   # look first
./slurm/ar/run_phase1.sh --dataset adult --seeds 0             # the timing run
# when it has finished and you have read the logs:
./slurm/ar/run_phase1.sh --dataset adult --seeds 1 2
```

**Bank** (CONFIRMED 2026-10-28, `status.md` §2.26-§2.27): Gate 1 passes on every
seed; its Phase-1 smoke must pass and `phase1-prereg-bank` be tagged before the
real run:

```bash
./slurm/ar/run_phase1.sh --dataset bank --seeds 0 --smoke     # the smoke
git tag phase1-prereg-bank && git push origin phase1-prereg-bank
./slurm/ar/run_phase1.sh --dataset bank --seeds 0 1 2
```

Running `--seeds 0 1 2` in one go also works; the seed-0 chain is simply a
cheaper way to find out how long each job really takes before three of each are
queued. Re-running a command that is already finished costs nothing: a folder
with `DONE` is never recomputed.

**What it submits** (protocol §8.2; 9 jobs for one seed, 19 for three):

| Order | Job | Where | What it does |
|---|---|---|---|
| 1 | `prepare` | CPU | data (§3, §13 G2) and rules (§4) for every seed, then the preflight again |
| 2 | `train_A` | 1 GPU per seed | `pretrain.py` with the §5.3 command line (S32, S33, S35) |
| 3 | `train_B` | 1 GPU per seed | `DPOFeatureAndTarget.py` from A (S34–S37) |
| 4 | `sample` × 4 per seed | 1 GPU each | {A, B} × {model, default}, 10,000 parsed rows (S40, S44) |
| 5 | `score` per seed | CPU | the floor and that seed's four tables (§7) |
| 6 | `gate2` | CPU | re-scores every table and writes the verdict (§9) |

**It refuses to start** only when the card is not CONFIRMED (§13 G10) or when
S42's `max_length` does not fit GPT-2's 1,024-token context (S46, §13 G7). The
refusal names the reason and submits nothing. **Gates never refuse** (the user,
2026-10-28): a Gate 1 count below S29's threshold is printed as a `GATE NOTE`
and the run goes ahead.

**Where the results appear**

| What | Path |
|---|---|
| Models, samples, logs | `runs/<name>/phase1/s<seed>/` (git-ignored) |
| Job logs and the submission record | `runs/<name>/logs/phase1/` |
| Per-table metrics | `runs/<name>/phase1/scores/` |
| The floor and the real-data reference | `results/ar/<name>/phase1/floor_and_real/` |
| **The Gate 2 verdict** | `docs/ar/<name>/gate2.md` and `results/ar/<name>/gate2.json` |

**Then note the verdict and go on.** `gate2.md` lists every condition per seed
with its artifact paths. Whatever it says -- `GO`, `STOP: no problem`, `STOP:
sampler only`, `Mixed` or `STOP: precondition failed` -- Phase 2 runs next, and
the verdict goes beside the results as a one-line note (gates are checks, not
deciders; the user, 2026-10-28).

## 2. Phase 2, per dataset (whatever Gate 2 says)

```bash
./slurm/ar/run_phase2.sh --dataset <name> [--seeds 0 1 2] [--smoke] [--dry-run]
```

It **refuses to start unless `results/ar/<name>/gate2.json` says `GO`**. It
submits (protocol §10.9):

| Order | Job | Where | What it does |
|---|---|---|---|
| 1 | `pool` per seed | 1 GPU | 30,000 rows from B in the model setting (§10.2) |
| 2 | `lever` | CPU | the lever check (§10.1). **If it escalates, the chain stops here** |
| 3 | `d123` | CPU | D1, D2, D3 with their efficiency metrics (§10.3–§10.5, §7.5) |
| 4 | `tune` | 1 GPU | the approved six-point grid on seed 0 (S74, §10.7) |
| 5 | `train_C` per seed | 1 GPU | C from B with the selected point (§10.6) |
| 6 | `sample` × 2 per seed | 1 GPU each | C in both settings (§10.6 step 4) |
| 7 | `score` per seed | CPU | D1, D2, D3 and C's two tables (§7) |
| 8 | `gonogo` | CPU | re-scores everything and writes the verdict (§11) |

Results: `runs/<name>/phase2/s<seed>/`, `results/ar/<name>/phase2/` (the lever
check, the efficiency table, the tuning table and selection) and **the verdict**
in `docs/ar/<name>/phase2.md` plus `results/ar/<name>/phase2/gonogo.json`.

A lever-check escalation stops the chain on purpose: the job exits 3, the chain
halts, the remaining steps stay in the queue unsubmitted, and nothing is wasted. Read
`results/ar/<name>/phase2/lever_check.md` and bring it to me — adapting the
method is a research decision, not a pipeline fix.

## 3. Watching a chain

**How the chain works.** A launcher writes every step, in dependency order, to
`runs/_chain/queue` (one line per job; a three-seed step becomes three one-seed
jobs) and submits only the first. Each job's exit trap (`ar_walltime` in
`slurm/ar/common.sh`) then does one of two things:

- exit 0 (including `[skip] ... already has DONE`): submit the next step;
- anything else: **halt** -- the failed step goes back to the head of the
  queue, `runs/_chain/halted` says which job and why, and nothing more is
  submitted until you resume.

So you have at most one chain job in SLURM at a time, which leaves your second
slot free for a `cpu_task` job. Launching a second dataset while a chain runs
appends its steps to the same queue: datasets run one after another.

```bash
slurm/ar/chain.sh status                          # active job, HALTED reason, next steps, last events
slurm/ar/chain.sh resume                          # after fixing a halt: retry the failed step, carry on
slurm/ar/chain.sh clear --yes                     # forget the whole queue (does not cancel a running job)
squeue -u $USER
sacct -j <jobid> --format=JobID,JobName%18,Elapsed,State,ExitCode
tail -f runs/<name>/logs/phase1/train_A-*.out     # one log per job
cat runs/<name>/logs/phase1/submitted-*.txt       # every queued step and its sbatch line
cat runs/_chain/history.log                       # every submission, finish and halt
grep -h '^\[time\]' runs/<name>/logs/phase1/*.out # each job's wall time
```

The old behaviour (every job submitted at once, linked by
`--dependency=afterok`) is still there as `AR_SUBMIT_MODE=direct`, but the
two-job limit refuses it for any real chain.

**Light CPU work as a job.** Since nothing may run on the login node:

```bash
sbatch slurm/ar/cpu_task.sbatch python -m pytest -q
sbatch slurm/ar/cpu_task.sbatch python -m assoc.b5_checks --dataset <name> --phase 1 --seeds 0 1 2
sbatch --time=03:00:00 slurm/ar/cpu_task.sbatch <any command>   # override a default
```

The log is `slurm/ar_cpu_task-<jobid>.out`. A `cpu_task` job never touches the
chain.

Every job prints `[time] <job>: wall time N s ... exit C` as its last line, and
every run folder's `manifest.json` records `duration_s`. After the first real
run, tighten the `--time` limits in `assoc/plan.py` (`JOB_MINUTES`) from those
numbers — the current values are estimates with a margin, scaled by each
dataset's serialized row length.

**Did a chain really succeed?** Four things must hold for every run folder
(`CLAUDE.md`): `DONE` exists, `manifest.json` exists, the outputs have the
expected row counts, and the log has no error or traceback. This checks all of
them at once, plus the frame hashes, the generation configs and `git status`
(run it as a `cpu_task` job, above):

```bash
sbatch slurm/ar/cpu_task.sbatch python -m assoc.b5_checks --dataset <name> --phase 1 --seeds 0 1 2
sbatch slurm/ar/cpu_task.sbatch python -m assoc.b5_checks --dataset <name> --phase 2 --seeds 0 1 2
```

## 4. When something fails

| Symptom | What it means | What to do |
|---|---|---|
| exit 75, "the GPU SLURM assigned ... has only N MiB free" | the device was not free | nothing was trained; the chain halted: `slurm/ar/chain.sh resume` |
| `CUDA out of memory` inside torch | the device filled up | same: `slurm/ar/chain.sh resume` |
| `chain.sh status` says HALTED | a step failed (its job id and exit code are named) | read that job's log, fix the cause, `slurm/ar/chain.sh resume`: the failed step is retried and finished folders are skipped |
| HALTED "submission of ... refused by sbatch" | SLURM refused the next step (e.g. `QOSMaxSubmitJobPerUserLimit`: you already have two jobs) | wait for a slot (`squeue -u $USER`), then `slurm/ar/chain.sh resume` |
| `OUT_OF_MEMORY` in `sacct`, or "oom-kill" in the log | the job went over its `--mem` | raise `#SBATCH --mem` in that script, then `slurm/ar/chain.sh resume` |
| "card ... has status DRAFT" | the card is not CONFIRMED (§13 G10) | that dataset is not runnable yet |
| "Gate 1 fails with N rules" | S29 failed for a seed (§13 G9) | that dataset is reported and stopped; **no threshold is ever changed for a dataset** |
| "S42 max_length ... exceeds GPT-2's 1024" | S46 | stop and ask me; no GPU job may run |
| `STOP: precondition failed` in `gate2.md` | a table is missing, short of 10,000 rows, or above the 5% parse-failure limit (§9.1, S55) | read the named table's `sample_stats.json`; bring it to me |
| the lever check escalated | mix-term rules carry most of B's gap (§10.1 step 3); the job exits 3 and the chain halts with the later steps unsubmitted | stop; bring `results/ar/<name>/phase2/lever_check.md` to me. Do not re-run past it: adapting the method is a research decision |
| a job waits with "Nodes required for job are DOWN, DRAINED or reserved" or `(Resources)` | the node's CPUs or memory are taken by other jobs | nothing to fix; it starts when they free up (`sinfo -p dgxv100,p100-standalone -o "%P %n %T %C %e"`) |
| "no grid point passed the utility guard" | §10.7 step 3 | stop; bring `tuning.md` to me |

**Retrying one job by hand** (outside the chain; mind the two-job limit).
Every job script takes the same three leading arguments — dataset, seeds
(`auto` for an array task), and a smoke tolerance (`-` for a real run). The
partition, CPUs, memory and GPU come from the script's own `#SBATCH` lines:

```bash
sbatch --time=02:30:00 slurm/ar/train_A.sbatch adult 0 -
sbatch --time=02:00:00 slurm/ar/sample.sbatch  adult 0 - B model 10000
sbatch --time=04:00:00 slurm/ar/gate2.sbatch   adult 0,1,2 -
```

A folder with `DONE` is never recomputed; a folder without `DONE` is deleted
before the retry, so a run never mixes old and new outputs. To force a rebuild,
delete that folder yourself (and only that folder).

## 5. Resuming

After a halt: fix the cause, then `slurm/ar/chain.sh resume`. The failed step
is submitted again and the chain carries on from there.

To start a phase over instead (for example after `chain.sh clear --yes`, or a
chain that was never queued), re-run the same `run_phase1.sh` /
`run_phase2.sh` command. Every job whose folder already has `DONE` prints
`[skip] ... already has DONE` and exits 0, so the chain walks forward to the
first unfinished step. Nothing is recomputed and no result changes. Do not
re-run a launcher while its old steps are still queued: they would be queued
twice (harmless, as the second copy skips, but slow).

## 6. Smoke tests (not results)

```bash
./slurm/ar/run_phase1.sh --dataset <name> --seeds 0 --smoke
./slurm/ar/run_phase2.sh --dataset <name> --seeds 0 --smoke
```

Tiny sizes (A 15 epochs of S32's 50 and B 1 of S34's 3, about a hundred pairs,
200 rows per setting, a 300-row pool) under
`runs/<name>/smoke/`, with the verdicts written to `runs/<name>/smoke/docs/` so
they can never be mistaken for the real ones. Everything a smoke run produces is
labelled SMOKE and is never a result. A 1-epoch A parses almost nothing, which
is why the smoke trains A a little longer; even so, a smoke's Gate 2 verdict is
always `STOP: precondition failed`, because 200 rows are not 10,000.

## 7. Disk

`runs/` lives on the 200 GB home volume (S82). One seed's Phase-1 outputs are
roughly 2 GB (A's two model folders plus B's), and Phase 2 adds C's model.
`df -h /u/student/2023/es23btech11010` before a three-seed run; DPO checkpoints
are already off (S36).

## 8. What to send me afterwards (Prompt 8)

For every dataset you ran:

- `docs/ar/<name>/gate2.md` and `results/ar/<name>/gate2.json`;
- `docs/ar/<name>/phase2.md` and `results/ar/<name>/phase2/gonogo.json`, if
  Phase 2 ran;
- the output of `python -m assoc.b5_checks --dataset <name> --phase 1 --seeds ...`
  (and `--phase 2`);
- `runs/<name>/logs/phase*/submitted-*.txt` and the `[time]` lines, so the
  report can state the real wall times;
- anything that failed twice, with its log.

Then send Prompt 8. I will verify every run against the CLAUDE.md success rule,
re-run both evaluators in a fresh process, and write `docs/ar/report.md`.
