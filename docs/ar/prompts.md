# Claude Code prompts

Run these one per Claude Code session, from the repository root on the login node, on branch `exp/ar-mining`.
- **Order.** Prompts 1–6 take Adult, the reference dataset, through Gate 2. Then:
  - Prompt 7 runs Phase 2 for a dataset whose Gate 2 you confirmed as GO;
  - Prompt 9 adds another dataset (once per dataset, one at a time);
  - Prompt 8 writes the report, covering every dataset run.
- Each prompt is self-contained. `CLAUDE.md` loads automatically; each prompt names the other documents to read.
- Move to the next prompt only when the current one's "Proceed when" holds.
- If a session is interrupted, resume it and say "Continue with Prompt N from where you stopped; check status.md first."
- Prompts 7 and 9 contain `<NAME>`: replace it with the dataset's card name (for example `adult` or `diabetes_UCI`) before sending.

---

## Prompt 1 — Intake and readiness (roadmap R0)

```text
PROMPT 1 — Intake and readiness (roadmap R0). No code in this prompt.

Objective: take over this research project from the handoff files and confirm you are ready to implement it. The research design is final. Do not redo the research or the repository audit.

Scope: read-only, with two exceptions: (a) if the handoff files are not committed yet, commit them; (b) after my answers, update the settings statuses and the decision log. No code, no installs, no jobs.

Do:
1. Read CLAUDE.md, docs/ar/status.md, docs/ar/roadmap.md and docs/ar/protocol.md in full. Read docs/ar/datasets.md §1 and §2.1, docs/ar/research_spec.md §3–§6, and markdowns/retabsyn_repo_audit.md §3, §4 and §8.
2. Verify the repo state against status.md §1:
   - branch exp/ar-mining; main at 59f4898;
   - no assoc/ code yet; handoff files present.
   Verify these sha256 values:
   - each file in reference/ar/ against status.md §2.5;
   - datasets/adult/data/adult.zip against protocol S02.
3. Spot-check only the code facts the protocol depends on. Cite file:line for each:
   - the DPOConfig call and the final sample() call in DPOFeatureAndTarget.py;
   - the SOURCE_LABEL logic in both scripts;
   - the checkpoint folder names that pretrain.py writes;
   - how pretrain.py passes kwargs to GReaT (needed for the --seed flag);
   - how smote.py decides which columns are categorical and which are rounded (needed for protocol S17);
   - that the retabsyn env imports be_great 0.0.9 and trl 0.13.0.
4. Report:
   (a) what you verified;
   (b) any discrepancy between the docs and the repo, and whether it affects the research design;
   (c) ONE numbered confirmation list, which I will answer in one message:
       - every protocol §1 setting with status DEFAULT, with its value, including the generality settings S14–S17, S46, S56–S58 and S62;
       - the Adult card values (datasets.md §1);
       - open questions Q2–Q5 from status.md §6, with the recommended answers;
   (d) anything that blocks R1.
5. Wait for my answers. Then:
   - set the confirmed settings to CONFIRMED (or apply my overrides) in protocol.md §1;
   - record the answers to Q2–Q5 in protocol.md §9/§11 and status.md §6;
   - record that the Adult card values are confirmed (the card file itself is written in Prompt 2);
   - add dated entries to the decision log in status.md §7;
   - tick R0 in status.md §5;
   - commit with the message "AR experiment: record confirmed settings".

Verify: every statement in your report cites a file:line or a command you ran.

Deliverables: the readiness report; after my answers, the committed updates to protocol.md and status.md.

Proceed to Prompt 2 when: no discrepancy blocks R1, and the confirmation list is answered.

Ask me only for: the confirmation list, and any discrepancy that would change the research design.
```

---

## Prompt 2 — Environment, generic loader and Adult data (roadmap R1)

```text
PROMPT 2 — Environment, generic data loader and Adult data (roadmap R1).

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/roadmap.md (R1), docs/ar/datasets.md §1, docs/ar/protocol.md §1, §2, §3, §5.2–5.3 and §13 (G1, G2, G8, G10).

Objective: a locked environment that runs vanilla A and B; a dataset-agnostic data loader driven by dataset cards; the prepared Adult data with exact counts.

Scope:
- in: environment, slurm/ar/common.sh, run/manifest/seed utilities, the Adult card, the generic loader, the G1 test, their tests, one short GPU env-check job;
- out: rule mining, flags in the vanilla scripts, full model runs.

Do:
1. Environment (S80):
   a. Clone retabsyn into retabsyn_ar and save `pip freeze` to env/freeze_before.txt.
   b. Install mlxtend==0.25.0, statsmodels and pytest. Run `pip check`.
   c. Save env/requirements.lock.txt and env/freeze_diff.txt.
   d. If torch, transformers, trl, be-great, datasets, numpy or pandas changed, undo and tell me.
2. Create slurm/ar/common.sh:
   - activate retabsyn_ar;
   - export HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1;
   - define REPO and RUNS in one place.
   New scripts get every home path from this file only.
3. Create assoc/ as a package with run utilities:
   - seeding of python, numpy and torch;
   - a manifest writer with the protocol §2.3 fields (including the dataset name and the card's sha256);
   - DONE handling;
   - deletion of unfinished run folders before a retry.
   Write tests for them.
4. Write configs/ar/datasets/adult.yaml from datasets.md §1, with status CONFIRMED (confirmed in Prompt 1).
5. Generic loader (protocol §13 G2; §3 is its Adult instance), e.g. `python -m assoc.prepare_data --dataset adult`:
   - support every card field in datasets.md §1, with a unit test per field on small hand-made tables;
   - run it for Adult seeds 0–2 on the login node;
   - commit results/ar/adult/data_manifest.json.
6. G1 test: scan assoc/ and slurm/ar/ for string literals equal to any card's column names or target classes, and fail on a match (allow-list inside the test, each entry with a reason).
7. Delete the stale __pycache__/ folders and .pytest_cache/ from the working tree (they are git-ignored leftovers).
8. Env-check job, slurm/ar/env_check.sbatch:
   - limits: 1 GPU, at most 30 minutes;
   - print the package versions and the GPU, and load gpt2 offline;
   - run the UNMODIFIED pretrain.py, then DPOFeatureAndTarget.py, on a 50-row slice of runs/adult/data/s0/adult_n1000_s0.csv:
     - pretrain: --duration 1, --N_aug 0, --split_label;
     - DPO: --epochs 1, --N_aug 0, --dpo_data 0, --max_seq_len 512;
   - write into runs/env_check/, with your manifest and DONE wrapper.
   Submit it, monitor it, and check it against the CLAUDE.md success rule.
9. If the env check fails inside TRL or datasets because of a version incompatibility:
   - apply the S80 fallback: rebuild the env from environment.x86_64.yml plus the same three packages;
   - re-lock, re-run, and report what happened.
10. Update status.md (§5 ticks with dates and artifact paths) and commit.

Verify:
- Data counts exactly match protocol §3.3: 48,842 raw rows; 3,620 with "?"; 45,222 clean; labels 34,014 / 11,208; test 9,045; pool 36,177; 1,000 / 500 / 500 per seed.
- The test file is identical across seeds.
- The G1 test passes, and assoc/ contains no Adult-specific value.
- In the env check, both scripts exit 0, the DPO log shows loss values, and the manifest and DONE exist.
- pytest passes.

Deliverables:
- env/;
- slurm/ar/common.sh and slurm/ar/env_check.sbatch;
- configs/ar/datasets/adult.yaml;
- assoc/ (runs, generic data preparation) and tests/;
- results/ar/adult/data_manifest.json;
- an updated status.md.

Proceed to Prompt 3 when: every check above passes. If only the GPU job is stuck in the queue, you may start Prompt 3's CPU work. Say that you did.

Ask me only if:
- a core package would change;
- the fallback environment also fails;
- the data counts differ for a reason other than a bug in your code.
```

---

## Prompt 3 — Rule mining, association metrics and profiler (roadmap R2, CPU only)

```text
PROMPT 3 — Rule mining, association metrics and profiler (roadmap R2). CPU only.

Read first: CLAUDE.md, docs/ar/status.md §2.1 and §2.5, docs/ar/protocol.md §1, §4, §7.1–7.2 and §13, docs/ar/datasets.md §1, §2.2 and §2.6, reference/ar/assoc_audit.py and reference/ar/generality_checks.py.

Objective: port the reference rule pipeline and metrics into dataset-agnostic assoc/ code. Prove they reproduce the REFERENCE numbers, freeze the Adult rule sets for seeds 0–2, write the profiler, and show that the code runs on other cards.

Scope:
- in: itemization, mining, validation, targets, groups, forbidden pairs, association metrics, raking, the hard filter, rejection and resampling, configs/ar/rules.yaml, the profiler, the generality smoke, tests;
- out: models, sampling, utility metrics.

Do:
1. Port reference/ar/assoc_audit.py into assoc/ modules. Keep the logic exactly; only restructure.
   - Take every dataset value from the card: the numeric columns, transaction_exclude and the target. Add S14 (near-constant columns) and the %g rule for numbers in categorical columns (protocol §4.1).
   - Read the rule settings from configs/ar/rules.yaml, whose values must equal protocol S11–S29.
   - Do not import reference/ code from assoc/.
2. Write the tests first:
   - the protocol §7.1 worked examples: wMAE 0.028 (plain MAE 0.060); the four exaggeration cases; retention 0.19; ESS 2.29 for weights 1, 1, 1, 5;
   - the itemization fixture in status.md §2.1, which must give the exact 13 labels;
   - frozen bins, unseen values, and the rule "column = text before the first '='";
   - S14 on a hand-made table (a column at a 99.5% share is left out; one at 98% is kept) and the %g rule (2.0 and 2 give the same item);
   - equivalence: on Adult seed-0 data, each ported function returns the same output as its reference counterpart (tests may import reference/ar/assoc_audit.py);
   - raking: after raking, every non-stuck rule's weighted confidence is within 1e-4 of its target.
   Tests that need the prepared Adult data must fail, not skip, when it is missing.
3. Run the pipeline for Adult seeds 0, 1 and 2. Write results/ar/adult/rules/s{s}/: bins.json, rules.json, forbidden.json and summary.json.
4. Regression: the counts must match the protocol §4.8 table exactly for every seed. Seed 0 must also match status.md §2.1:
   - the bins and the 112-item vocabulary;
   - the training-side Married→Male counts (mining, validation, all training rows).
   Do not read the test split here; floor values are checked in Prompt 4 through the scorer. If anything differs, check data preparation first (optionally run the protocol §3.4 equivalence check), then the port.
5. Run Gate 1 (S29) for each seed and record it in status.md.
6. Profiler (protocol §13 G5), e.g. `python -m assoc.profile --dataset adult`:
   - Part A on the whole source file (per-column counts only), Part B on the pool only, including the SMOTE check and the token counts;
   - test it against its Adult REFERENCE output (status.md §2.1, "Generic-rule checks on Adult"): exactly the two dependency flags education ↔ education-num, determination flags for education and education-num only, no near-constant column, no leakage flag;
   - commit results/ar/adult/profile.md and profile.json.
7. Generality smoke (SMOKE, not results):
   - write DRAFT cards for wilt and diabetes_UCI from datasets.md §2.6 and §2.2, using the proposed values;
   - for each, run data preparation, the profiler and seed-0 rule mining, writing only under runs/<d>/smoke/;
   - report runtimes, counts and any failure. Fix generic-code bugs, keeping every Adult check passing;
   - commit the DRAFT cards. Do not interpret or commit the smoke outputs.
8. Optional, if time allows: reproduce the STAND-IN table in status.md §2.3.
   - Run reference/ar/assoc_audit.py --demo in a temporary folder with adult-all.csv; protocol §3.4 gives its URL and sha256.
   - Label the result STAND-IN.
9. Update status.md and commit.

Verify:
- pytest passes, including the G1 test;
- the regression is exact for all seeds;
- Gate 1 passes;
- the profiler's Adult output matches the REFERENCE;
- the smoke ran end to end on both DRAFT cards.

Deliverables: the assoc/ modules (including assoc/profile.py), configs/ar/rules.yaml, the DRAFT cards for wilt and diabetes_UCI, tests/, results/ar/adult/rules/s{0,1,2}/, results/ar/adult/profile.*, an updated status.md.

Proceed to Prompt 4 when: the regression is exact, Gate 1 passes for all seeds, and the profiler check and the generality smoke pass.

Ask me only if:
- the regression cannot be made exact without changing a binding setting;
- Gate 1 fails;
- the profiler's Adult output differs from the REFERENCE for a reason other than a bug;
- the smoke shows a problem that the generic rules (protocol §13) do not cover.
```

---

## Prompt 4 — ReTabSyn/GReaT integration (roadmap R3)

```text
PROMPT 4 — ReTabSyn/GReaT integration (roadmap R3).

Read first: CLAUDE.md, docs/ar/status.md §2.4 and §4, docs/ar/protocol.md §1, §2, §5, §6, §7, §8 and §13 (G6, G7), and reference/ar/retabsyn_calibration.py (only its sample_with_order function, as a reference for order logging).

Objective: everything needed to train A and B, sample them, and score the samples, for any dataset card, ready for the cluster.

Scope:
- in: the protocol §5.2 flags, assoc/sample.py, the augmented-frame hash helper, the full scorer (§7.1–7.6) for binary, multiclass and regression targets, floor and real-data references for Adult, job scripts with a dry-run, two short GPU checks;
- out: full training runs, Phase-2 code.

Do:
1. Add the protocol §5.2 flags to pretrain.py and DPOFeatureAndTarget.py, and nothing else.
   - When a flag is absent, the code must pass exactly the same arguments as before: build the extra kwargs only from flags that were given.
   - Include `git diff main -- pretrain.py DPOFeatureAndTarget.py` in your report.
2. Write the augmented-frame helper:
   - it reproduces the vanilla SMOTE augmentation (same call, same arguments) and hashes the result;
   - test it against a direct call of smote.generate_smote_synthetic.
   The training wrappers record this hash in A's and B's manifests.
3. Write assoc/sample.py exactly as protocol §6 specifies:
   - take the columns, their order and their types from the card;
   - rebuild GReaT the way DPOFeatureAndTarget.py does;
   - compute max_length (S42) and stop if it exceeds 1,024 tokens (S46);
   - set top_k and temperature per setting, and log the effective generation config;
   - run your own seeded loop, mirroring be_great 0.0.9's _legacy_sample (do not modify be_great);
   - use the strict parser;
   - write order.csv, sample_stats.json, the manifest and DONE.
   Unit-test the parser and the order logging on hand-written texts, for the Adult card and for the wilt DRAFT card.
4. Write assoc/score.py for protocol §7.1–7.6: association metrics (from Prompt 3), the forbidden rate, utility for all three target types (§7.3), DCR and exact copies, and sampling diagnostics.
   - Test the utility code on tiny hand-made binary, multiclass and regression tables with hand-computed expected values, including class alignment and the missing-class flag.
   - Run it for each Adult seed on the 1,000 real training rows (the floor and the real-data utility reference).
   - Regression for seed 0, against status.md §2.1:
     - floor target wMAE 0.0295, exaggeration +0.0119, retention 1.015;
     - floor held-out wMAE 0.0292;
     - real test forbidden rate 0.63%;
     - test-side Married→Male counts: 4,149 / 3,683.
   - Commit the small tables to results/ar/adult/phase1/floor_and_real/.
5. Write job scripts in slurm/ar/:
   - train_A.sbatch and train_B.sbatch, as arrays over seeds;
   - sample.sbatch, as an array over seed × model × setting;
   - score.sbatch;
   - submit_phase1.sh --dataset <d>, which chains them with --dependency=afterok and supports --dry-run and --smoke (the smoke switch only shrinks sizes). The dry-run also runs the S46 context check (protocol §13 G7).
   Requirements for every job:
   - absolute paths, with its own run folder as the working directory;
   - skip if DONE exists; delete unfinished folders before a retry;
   - write the manifest; keep logs inside the run folder.
   Derive A's checkpoint folder names from pretrain.py's naming code; do not hardcode them.
6. GPU check A, the vanilla path: re-run the env-check tiny job with the MODIFIED scripts and NO new flags. It must still succeed, with the same outputs produced.
7. GPU check B, the sampler: on the env-check model, sample 200 rows in each setting. Confirm:
   - the logged generation config shows top_k 0 and 50;
   - the parse-failure rate is reported;
   - the augmented-frame hash matches.
8. Run submit_phase1.sh --dataset adult --dry-run. It must print every command of the protocol §8.2 matrix with the protocol §5.3 flags.
9. Update status.md and commit.

Verify:
- pytest passes, including the G1 test;
- the diff of the vanilla files is limited to the flags;
- GPU checks A and B pass;
- the dry-run covers 3 A jobs, 3 B jobs, 12 sampling jobs and the scoring.

Deliverables:
- the flagged vanilla scripts;
- the assoc/ sampler, scorer and helpers;
- slurm/ar/*;
- tests/;
- results/ar/adult/phase1/floor_and_real/;
- an updated status.md.

Proceed to Prompt 5 when: every check above passes.

Ask me only if:
- a flag cannot be added without changing default behaviour;
- the sampler cannot mirror the vanilla generation call;
- a utility or privacy detail in protocol §7.3–7.4 is impossible as written.
```

---

## Prompt 5 — Real-model smoke test, preregistration, Adult seed-0 run (roadmap R4)

```text
PROMPT 5 — Real-model smoke test, preregistration, Adult seed-0 timing run (roadmap R4).

Read first: CLAUDE.md, docs/ar/status.md §5–§6, and docs/ar/protocol.md §5.4, §6, §8 and §9.

Objective:
- prove the full chain works with the real GReaT/ReTabSyn models;
- freeze the plan with the tag phase1-prereg-adult;
- run Adult seed 0 at full settings, which also measures run times.

Scope:
- in: the smoke run, preregistration, the full seed-0 chain, the --time limits;
- out: seeds 1–2, and any interpretation of calibration results.

Do:
1. Smoke run through SLURM: `submit_phase1.sh --dataset adult --smoke --seeds 0`, writing to runs/adult/smoke/. These are not results. Use tiny sizes: A for 1 epoch, B for 1 epoch on about 100 pairs, and 200 rows per sampling setting. Then score.
2. Smoke checks:
   - every job exits 0, and every step has DONE and a manifest;
   - B's trainer log shows rewards/margins increasing;
   - the parse-failure rate is logged and below 5%;
   - the effective generation config matches each setting;
   - the augmented-frame hashes match;
   - `git status` shows nothing written outside runs/ except files you meant to create.
   Fix ordinary failures yourself and re-run. Record the results in status.md, labelled SMOKE.
3. Preregistration:
   - if Q2–Q5 (status.md §6) are not all answered, ask me now and wait;
   - commit protocol.md, status.md, configs/ar/* (including the Adult card) and results/ar/adult/rules/*;
   - tag phase1-prereg-adult and push the tag along with the branch.
4. Seed-0 full chain (protocol §5.3 and §8): A0, then B0, then the 4 sampling tasks (A/B × model/default, 10,000 rows each), then scoring. Monitor it and verify every step.
5. Set each job type's --time to about 2× its measured duration. Commit.
6. Record in status.md: the timings, the seed-0 verification, and the artifact paths. Do NOT interpret the seed-0 calibration numbers yet.

Verify:
- the CLAUDE.md success rule for every job;
- each seed-0 table has exactly 10,000 rows.

Deliverables: the smoke report, the phase1-prereg-adult tag, the seed-0 artifacts, the updated time limits, an updated status.md.

Proceed to Prompt 6 when: the smoke checks pass, the tag exists, and the seed-0 chain is verified.

Ask me only if:
- Q2–Q5 are still open;
- a fix would change a setting, vanilla behaviour or the environment;
- the GPU node is unavailable for more than a day.
In that last case, meanwhile implement the fidelity metrics (protocol §7.7) and the plotting and report scripts on CPU.
```

---

## Prompt 6 — Adult Phase 1 experiments and Gate 2 (roadmap R5)

```text
PROMPT 6 — Adult Phase 1 experiments and Gate 2 (roadmap R5).

Read first: CLAUDE.md, docs/ar/status.md, and docs/ar/protocol.md §7–§9 and §12.

Objective: complete Adult's Phase-1 run matrix, score it, and give the Gate 2 verdict.

Scope:
- in: seeds 1–2 (A, B and 4 sampling tasks each), the optional B_lib run (S38), scoring every table, fidelity metrics if implemented, plots, docs/ar/adult/gate2.md;
- out: any Phase-2 code, other datasets.

Do:
1. Submit the rest of the matrix with submit_phase1.sh --dataset adult --seeds 1 2 (plus B_lib if you are doing it). Monitor it, and resubmit a failed task once after fixing an ordinary cause.
2. Verify every run with the CLAUDE.md success rule.
3. Score all 12 tables, plus the floors and B_lib. Write results/ar/adult/phase1/:
   - per-seed metric tables: target, held-out and hard rules; forbidden pairs; utility; DCR and exact copies; parse failures; order diagnostics;
   - a summary table with mean ± SD;
   - the protocol §12 plots for Phase 1.
4. Check the Gate 2 preconditions (protocol §9.1). If any fails, stop and report.
5. Apply Gate 2 (protocol §9.2, with the confirmed Q2/Q3 readings) mechanically to the target rules in the model setting. Write docs/ar/adult/gate2.md:
   - the inputs, with artifact paths;
   - each condition, evaluated per seed;
   - the verdict;
   - the default-setting comparison (RQ3);
   - B versus A.
6. Recompute every Gate 2 input from the saved samples in a fresh process, and confirm it matches.
7. Update status.md and commit. Then STOP: show me the Gate 2 table and verdict, and wait.

Verify: the independent recomputation matches exactly.

Deliverables: results/ar/adult/phase1/, docs/ar/adult/gate2.md, an updated status.md.

Proceed: when I confirm the verdict and pick the next step: Prompt 7 for adult (only after GO), Prompt 9 for another dataset, or Prompt 8.

Ask me only if:
- a precondition fails;
- the verdict is "mixed".
```

---

## Prompt 7 — Phase 2 for one dataset: post-hoc baselines and calibration DPO (roadmap R6; only after I confirm GO)

```text
PROMPT 7 — Phase 2 for dataset <NAME>: post-hoc baselines and calibration DPO (roadmap R6). Run this only after I have confirmed GO at Gate 2 for <NAME>.

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/research_spec.md §5–§6, docs/ar/protocol.md §10–§13, docs/ar/<NAME>/gate2.md, and reference/ar/retabsyn_calibration.py.

Objective: test H1 on <NAME>. Does the calibration-DPO stage C fix B's association calibration better, or more cheaply, than raking (D2, D3)?

Scope: the lever check, pools, D1–D3, C (pairs, collator, trainer, tests, tuning, runs), optional E, scoring, the go/no-go, all for <NAME>.

Do:
1. Lever check (protocol §10.1), for every seed. Write results/ar/<NAME>/phase2/lever_check.*.
   If the rules whose error is mainly "mix" carry most of B's gap, STOP and ask me: adapting the method is a research decision.
2. Pools: 30,000 rows per seed from B in the model setting.
3. D1, D2 and D3 (protocol §10.3–10.5) for each seed, with the efficiency metrics (protocol §7.5).
4. C implementation. If assoc/calibrate.py does not exist yet, port reference/ar/retabsyn_calibration.py into it without redesigning it: the pair builder (combine="sum"), SoftPreferenceCollator and CalibratedDPOPositiveTrainer, dataset-agnostic like the rest of assoc/. Its trainer was never executed, so these tests must pass BEFORE any training:
   - with q = 1, the loss equals DPOUtils.DPOPositiveTrainer's loss exactly on a batch;
   - pref_prob survives TRL 0.13 preprocessing and reaches the loss;
   - a decoded tokenized pair shows ", " at the prompt/completion junction and ends with EOS;
   - a short GPU overfit run of about 20 pairs moves P(b | context) in the direction of λ.
   If it already exists from an earlier dataset, re-run these tests (the overfit test on <NAME>'s pairs).
5. Tuning (S74, protocol §10.7): propose a small grid for seed 0 of <NAME> (learning rate, epochs, batch). For a later dataset, propose the grid approved before, unless there is a reason not to.
   - Selection rule: the lowest target-rule wMAE against the 1,000-row targets, on a fresh 10,000-row model-setting sample.
   - Guard: the primary utility (S58) must not fall by more than 0.01, measured on the 1,000 real training rows.
   - Never use the test split or held-out rules.
   Ask me ONCE to approve the grid, then run it.
6. Run C for all seeds with the chosen setting. Sample 10,000 rows in each setting. Do a second round only if S75 has been decided.
7. Run E only if S77 has been decided.
8. Score A, B, C, D1–D3 (and E if run). Apply the go/no-go (protocol §11, with the confirmed Q4 readings) mechanically. Write docs/ar/<NAME>/phase2.md.
9. Recompute the deciding numbers in a fresh process. Update status.md and commit. STOP: show me the go/no-go table and wait.

Verify: the independent recomputation matches; pytest passes, including the Adult REFERENCE checks.

Deliverables: assoc/calibrate.py and its tests, results/ar/<NAME>/phase2/, docs/ar/<NAME>/phase2.md, an updated status.md.

Ask me only for:
- the lever-check escalation;
- approval of the tuning grid;
- S75, S76 or S77 if they are needed;
- blocking failures.
```

---

## Prompt 8 — Results audit and reproducible report (roadmap R7)

```text
PROMPT 8 — Results audit and reproducible report (roadmap R7), covering every dataset run.

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/protocol.md §12–§13, docs/ar/research_spec.md §3, and every docs/ar/*/gate2.md and docs/ar/*/phase2.md that exists.

Objective: an honest, reproducible report in which every number traces to an artifact.

Do:
1. Inventory, per dataset: list every run folder the results use, with its DONE and manifest status, git commit, card hash, config hash and env lock hash.
2. Claim audit: for every number in each gate2.md and phase2.md, recompute it from the saved artifacts in a fresh process and compare. If available, have a fresh subagent that has not seen your work independently check the claims against the artifacts.
3. Reproducibility check:
   - re-run the scorer end to end from the saved samples;
   - for each dataset, re-run rule mining for seed 0 and compare it with results/ar/<d>/rules/s0/;
   - state the tolerance used for floating-point comparisons.
4. Write docs/ar/report.md with:
   - the question and hypotheses, quoted from research_spec.md §3 without changes;
   - exactly what was run, per dataset: the matrix, the settings with their S-IDs, the CONFIRMED card and its decisions, the env lock hash, commits and tags;
   - one results section per dataset: per seed and as mean ± SD, every number labelled ACTUAL with its artifact path;
   - a cross-dataset summary table and figure (protocol §12). Never pool metrics across datasets, and never claim a result from one dataset for another;
   - REFERENCE, TOY and STAND-IN evidence in a separate, labelled section;
   - each dataset's Gate 2 outcome and, where Phase 2 ran, its go/no-go outcome;
   - a claims table: what is shown, and what is not;
   - deviations from the protocol, each with its decision-log entry;
   - limitations;
   - exact commands to reproduce everything.
   Put the figures in results/ar/<d>/figures/ and results/ar/figures/.
5. Make the final update to status.md, commit, and tag ar-report-v1.

Verify: the claim audit has no unexplained mismatches.

Deliverables: docs/ar/report.md, the figures, the final status.md, the tag ar-report-v1.

Ask me only if: a claim cannot be reproduced, or the report would have to state something the artifacts do not support.
```

---

## Prompt 9 — Add a dataset (roadmap RD; once per dataset, after Prompt 6)

```text
PROMPT 9 — Add dataset <NAME> (roadmap RD). Run this only after Adult's Gate 2 (Prompt 6), for one dataset at a time.

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/roadmap.md (RD), docs/ar/datasets.md §1 and the section for <NAME>, and docs/ar/protocol.md §1, §3, §4, §8, §9 and §13.

Objective: run Phase 1 and Gate 2 on <NAME> with the unchanged code.

Scope:
- in: the card, the profiler, data preparation, rules, Gate 1, the smoke run, preregistration, the Phase-1 matrix, scoring, Gate 2;
- out: Phase 2 (Prompt 7); any change to rules, metrics or thresholds.

Do:
1. Card draft and profile:
   - if configs/ar/datasets/<NAME>.yaml does not exist, write it from datasets.md with the proposed values, status DRAFT. If <NAME> is not in datasets.md, its file is datasets/<NAME>/source/<NAME>.csv and its target is the column I name below (or ask me for it); draft every other field from the profiler, add a section for <NAME> to datasets.md, and treat every field as an open decision in step 2;
   - run the profiler (protocol §13 G5) and commit results/ar/<NAME>/profile.md and profile.json.
2. Decisions. Show me ONE numbered list:
   - every open decision for <NAME> in datasets.md, plus any new issue the profiler flags (dependencies, near-constant columns, leakage, SMOTE values that never occur in the training rows, the context limit);
   - for each: the evidence, with the profile file it comes from, and your recommendation.
   Wait for my answers. Then:
   - write the card with my answers, status CONFIRMED. If I overrode a row-level decision (NA markers, value fixes, the target), re-run the profiler's Part B and show me any column-level recommendation that changed;
   - record the decisions in status.md §7 and commit.
3. Data and rules (CPU):
   - prepare the data for seeds 0–2 and check the card's expected values (for a new dataset, the source facts in datasets.md; record the derived counts in the card and the data manifest);
   - mine and validate rules for seeds 0–2; write results/ar/<NAME>/rules/s{s}/;
   - apply Gate 1 (S29). If it fails for any seed, STOP: report the counts and wait. Do not change any threshold.
4. Smoke run: `submit_phase1.sh --dataset <NAME> --smoke --seeds 0`, with the protocol §5.4 and §6 checks. Record it in status.md as SMOKE.
5. Preregistration: commit the CONFIRMED card, configs and results/ar/<NAME>/rules/*. Tag phase1-prereg-<NAME> and push the tag with the branch.
6. Phase 1: seed 0 first, as this dataset's timing run (set its --time to about 2× the measured durations), then seeds 1–2. Verify every run with the CLAUDE.md success rule.
7. Score all 12 tables, plus the floors and the real-data references. Write results/ar/<NAME>/phase1/. Check the preconditions (protocol §9.1); if any fails, stop and report.
8. Apply Gate 2 mechanically (protocol §9.2, with the confirmed Q2/Q3 readings). Write docs/ar/<NAME>/gate2.md. Recompute every Gate 2 input in a fresh process and confirm it matches.
9. Update status.md (§5, including the per-dataset table) and commit. STOP: show me the Gate 2 table and verdict, and wait.

Code changes: bug fixes only, each with a test, and every Adult REFERENCE check must still pass. If <NAME> needs a new card field, or a change to a rule, metric or threshold, stop and ask.

Verify:
- the expected counts match;
- every run meets the success rule, and every table has exactly 10,000 rows;
- the independent recomputation matches;
- pytest passes, including the Adult REFERENCE checks and the G1 test.

Deliverables: configs/ar/datasets/<NAME>.yaml (CONFIRMED), results/ar/<NAME>/ (data manifest, profile, rules, phase1), docs/ar/<NAME>/gate2.md, the tag phase1-prereg-<NAME>, an updated status.md.

Proceed: when I confirm the verdict. If GO: Prompt 7 for <NAME>. Otherwise: Prompt 9 for the next dataset, or Prompt 8.

Ask me only for: the card decisions, a Gate 1 failure, a failed precondition, the Gate 2 verdict, or a blocker.
```
