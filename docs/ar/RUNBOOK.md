# Runbook: running the experiments

Everything is built and smoke-tested (roadmap B5). This file is how **you** run
the real experiments. Each phase is one command per dataset; the pipeline
submits every SLURM job in the right order and refuses to start if a
precondition does not hold.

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
squeue                                            # who else is on the node
```

- Run every command on the **login node**. The pipelines only submit jobs; they
  never train or sample themselves.
- The conda environment is handled by the job scripts (`slurm/ar/common.sh`
  activates `retabsyn_ar` by prefix and sets the offline flags). You do not need
  to activate anything.
- The partition is `cse-ai-gpu-all` and the usable GPU node is `dgx-v100-01`
  (`dgx-p100-01` has been down since 2026-09-26).
- **Two recorded deviations from vanilla are always on** (protocol §5.2, `status.md` §4.3):
  every B command passes `--allow_degenerate_perturbation`, without which the pair
  builder raises on Adult, and B runs per-device batch 16 with
  `--gradient_accumulation_steps 4` (since 2026-10-26, `status.md` §2.14; first
  32 x 2), keeping S34's effective batch at 64 while cutting the peak memory. B
  also passes `--join_with_separator` (Q16, §2.12-§2.13). Both appear in every B command line and every B
  manifest, and neither changes a threshold or a setting.
- **The node is shared and does not isolate GPUs.** A device SLURM hands out can
  already be full of another user's process. Every GPU job therefore checks its
  assigned device first and exits with code 75 and the message "the GPU SLURM
  assigned ... has only N MiB free" instead of failing inside torch. If you see
  that, nothing was trained: wait until `squeue` is quieter and submit again.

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

A lever-check escalation stops the chain on purpose: the remaining jobs are left
`DependencyNeverSatisfied` and nothing is wasted. Read
`results/ar/<name>/phase2/lever_check.md` and bring it to me — adapting the
method is a research decision, not a pipeline fix.

## 3. Watching a chain

```bash
squeue -u $USER                                   # PD = waiting on a dependency
sacct -j <jobid> --format=JobID,JobName%18,Elapsed,State,ExitCode
tail -f runs/<name>/logs/phase1/train_A-*.out     # one log per job
cat runs/<name>/logs/phase1/submitted-*.txt       # every job id and sbatch line
grep -h '^\[time\]' runs/<name>/logs/phase1/*.out # each job's wall time
```

Every job prints `[time] <job>: wall time N s ... exit C` as its last line, and
every run folder's `manifest.json` records `duration_s`. After the first real
run, tighten the `--time` limits in `assoc/plan.py` (`JOB_MINUTES`) from those
numbers — the current values are estimates with a margin, scaled by each
dataset's serialized row length.

**Did a chain really succeed?** Four things must hold for every run folder
(`CLAUDE.md`): `DONE` exists, `manifest.json` exists, the outputs have the
expected row counts, and the log has no error or traceback. This checks all of
them at once, plus the frame hashes, the generation configs and `git status`:

```bash
python -m assoc.b5_checks --dataset <name> --phase 1 --seeds 0 1 2
python -m assoc.b5_checks --dataset <name> --phase 2 --seeds 0 1 2
```

## 4. When something fails

| Symptom | What it means | What to do |
|---|---|---|
| exit 75, "the GPU SLURM assigned ... has only N MiB free" | another user's process holds the device | nothing was trained; submit the same command again when `squeue` is quieter |
| `CUDA out of memory` inside torch | the device filled up after the check | same: submit again |
| `DependencyNeverSatisfied` on everything downstream | an earlier job failed | read that job's log, fix the cause, submit the same command again: finished folders are skipped |
| "card ... has status DRAFT" | the card is not CONFIRMED (§13 G10) | that dataset is not runnable yet |
| "Gate 1 fails with N rules" | S29 failed for a seed (§13 G9) | that dataset is reported and stopped; **no threshold is ever changed for a dataset** |
| "S42 max_length ... exceeds GPT-2's 1024" | S46 | stop and ask me; no GPU job may run |
| `STOP: precondition failed` in `gate2.md` | a table is missing, short of 10,000 rows, or above the 5% parse-failure limit (§9.1, S55) | read the named table's `sample_stats.json`; bring it to me |
| the lever check escalated | mix-term rules carry most of B's gap (§10.1 step 3); the job exits 3 and everything downstream stays `DependencyNeverSatisfied` | stop; bring `results/ar/<name>/phase2/lever_check.md` to me. Do not re-run past it: adapting the method is a research decision |
| a GPU job waits with "Nodes required for job are DOWN, DRAINED or reserved" | the node's CPUs are all taken by other jobs, not its GPUs | nothing to fix; it starts when CPUs free up (`sinfo -p cse-ai-gpu-all -o "%n %T %C"`) |
| "no grid point passed the utility guard" | §10.7 step 3 | stop; bring `tuning.md` to me |

**Retrying one job by hand.** Every job script takes the same three leading
arguments — dataset, seeds (`auto` for an array task), and a smoke tolerance
(`-` for a real run):

```bash
sbatch --time=02:30:00 slurm/ar/train_A.sbatch adult 0 -
sbatch --time=02:00:00 slurm/ar/sample.sbatch  adult 0 - B model 10000
sbatch --time=04:00:00 slurm/ar/gate2.sbatch   adult 0,1,2 -
```

A folder with `DONE` is never recomputed; a folder without `DONE` is deleted
before the retry, so a run never mixes old and new outputs. To force a rebuild,
delete that folder yourself (and only that folder).

## 5. Resuming

Re-run the same `run_phase1.sh` / `run_phase2.sh` command. The chain is
submitted again, and every job whose folder already has `DONE` prints
`[skip] ... already has DONE` and exits 0, so the chain walks forward to the
first unfinished step. Nothing is recomputed and no result changes.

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
