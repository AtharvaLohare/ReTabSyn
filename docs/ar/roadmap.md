# Roadmap: phases, deliverables, completion criteria

The work has two parts (decision log, 2026-10-11):
1. **Build (B0–B5, Prompts 1–6).** Claude Code implements and tests everything, for every chosen dataset, Phase 1 and Phase 2, and proves it with tiny smoke runs through SLURM. No full experiment runs here.
2. **Run (RUN, done by the user).** The experiments run as SLURM batches with `docs/ar/RUNBOOK.md`. Then Claude Code audits them and writes the report (R, Prompt 8). A dataset can be added later with BD (Prompt 7).

Each phase maps to one prompt in `notes/prompts.md`. Work only on the phase your current prompt names.
- Procedures and settings: `protocol.md`. Generic rules for all datasets: `protocol.md` §13.
- Ticks and evidence: `status.md` §5.

`<d>` is a dataset name.

## B0 — Intake and decisions (Prompt 1)
**Tasks:** read the handoff; verify the repo state and hashes; spot-check the code facts; one decision list: every DEFAULT setting (including S14–S17, S46, S56–S58, S62), the Adult card, Q2–Q5, S74 (how the grid is approved), S75–S77, and which datasets get cards now; record the answers.

**Done when:** every DEFAULT is CONFIRMED or overridden; S75–S77 are decided; the dataset list is recorded.

**Wait for the user:** yes, for the decision list.

## B1 — Environment, generic loader, Adult data (Prompt 2)
**Tasks:** the `retabsyn_ar` env and lock file; `slurm/ar/common.sh`; run, manifest and seed utilities; the Adult card (CONFIRMED); the generic loader supporting every card field in `datasets.md` §1; the G1 test; the env-check GPU job; removal of stale caches.

**Deliverables:** `env/`, `slurm/ar/common.sh`, `slurm/ar/env_check.sbatch`, `configs/ar/datasets/adult.yaml`, `assoc/` (runs, data), `tests/`, `results/ar/adult/data_manifest.json`.

**Done when:** the Adult counts match protocol §3.3 exactly; the env check meets the CLAUDE.md success rule; pytest passes, including the G1 test.

## B2 — Rules, metrics, profiler and dataset cards (Prompt 3, CPU)
**Tasks:** port `reference/ar/assoc_audit.py`, dataset-agnostic, tests first; equivalence tests; Adult seeds 0–2 and Gate 1; the profiler, checked against its Adult REFERENCE output; the wilt smoke; DRAFT cards and profiles for the chosen datasets; one card decision list; CONFIRMED cards; data, rules and Gate 1 for every chosen dataset.

**Deliverables:** `assoc/` modules including `assoc/profile.py`; `configs/ar/rules.yaml`; `configs/ar/datasets/*.yaml`; `results/ar/<d>/` (data manifest, profile, rules) for every chosen dataset.

**Done when:** the protocol §4.8 table matches exactly; Adult's Gate 1 passes; the profiler's Adult output matches protocol §13 G5; every chosen dataset has a CONFIRMED card and a recorded Gate 1 result.

**Wait for the user:** yes, for the card decisions.

## B3 — Model integration, sampler, scorer, Gate 2 evaluator (Prompt 4)
**Tasks:** the protocol §5.2 flags (diff limited to them); the augmented-frame hash helper; `assoc/sample.py` with the S46 check; the scorer for all three target types; floors and real-data references for every CONFIRMED dataset; the Gate 2 evaluator (`assoc.gate2`); GPU checks of the vanilla path and the sampler.

**Done when:** all tests pass; the Adult seed-0 floor and test-side counts match `status.md` §2.1; the Gate 2 evaluator gives every outcome on its test tables; both GPU checks pass.

## B4 — Phase-2 code and go/no-go evaluator (Prompt 5)
**Tasks:** the lever check; D1–D3 with efficiency metrics; the C port and its four tests; the tuning runner and selection rule; the grid (approved once, written to `configs/ar/phase2.yaml`); the go/no-go evaluator (`assoc.gonogo`).

**Done when:** all tests pass, including the four C tests; the grid is approved.

**Wait for the user:** yes, for the grid.

## B5 — Batch pipelines, smoke, runbook, preregistration (Prompt 6)
**Tasks:** the job scripts; `run_phase1.sh` and `run_phase2.sh` with `--dry-run` and `--smoke`; time limits; end-to-end smoke through SLURM for every CONFIRMED dataset (Phase 1) and for Adult (Phase 2); `docs/ar/RUNBOOK.md`; tags `phase1-prereg-<d>`.

**Done when:** every dry-run prints the full matrix; every smoke chain completes and passes its checks; the tags exist.

## BD — Add a dataset later (Prompt 7; optional)
**Tasks:** card, profile, decisions, CONFIRMED card; data, rules, Gate 1; a Phase-1 smoke; the tag; the runbook entry. Bug fixes only; a new card field or a change to a rule, metric or threshold is a stop-and-ask.

**Wait for the user:** yes, for the card decisions.

## RUN — Experiments (the user, with `docs/ar/RUNBOOK.md`)
- Phase 1 per dataset with `run_phase1.sh --dataset <d>` (Adult seed 0 first). It ends by writing `docs/ar/<d>/gate2.md`; the verdict is a note beside the results, never a stop (the user, 2026-10-28).
- Phase 2 per dataset with `run_phase2.sh --dataset <d>`, right after Phase 1 and whatever Gate 2 says. A lever-check escalation is noted and the chain goes on; it ends by writing `docs/ar/<d>/phase2.md` (gates are checks, not deciders; the user, 2026-10-28).
- A "Mixed" verdict or a lever-check escalation goes to the user (and to Claude Code in Prompt 8) before anything else runs for that dataset.

## R — Audit and report (Prompt 8)
**Tasks:** inventory and verification of every run; re-running the evaluators in a fresh process; reproducibility checks; `docs/ar/report.md` with one section per dataset and a cross-dataset summary; the tag `ar-report-v1`.

**Done when:** the claim audit finds no unexplained mismatch.
