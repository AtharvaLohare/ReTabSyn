# Claude Code prompts

**How the work is split.**
- **Prompts 1–6 build everything:** the whole pipeline for every dataset, Phase 1 and Phase 2, tested, with SLURM batch pipelines and a runbook. Claude Code proves the pipelines work end to end with tiny smoke runs, but runs no full experiment.
- **You then run the experiments as SLURM batches** with the commands in `docs/ar/RUNBOOK.md` (written in Prompt 6): one command per dataset for Phase 1, which ends by writing that dataset's Gate 2 verdict; one command per dataset for Phase 2, which refuses to start unless that verdict is GO and ends by writing the go/no-go.
- **Prompt 7** adds a dataset later (cards, smoke test, tag; no full runs). **Prompt 8** audits the finished runs and writes the report.

Run one prompt per Claude Code session, from the repository root on the login node, on branch `exp/ar-mining`.
- Each prompt is self-contained. `CLAUDE.md` loads automatically; each prompt names the other documents to read.
- Move to the next prompt only when the current one's "Proceed when" holds.
- If a session is interrupted, resume it and say "Continue with Prompt N from where you stopped; check status.md first."
- Prompt 7 contains `<NAME>`: replace it with the dataset's name before sending.

---

## Prompt 1 — Intake and every decision up front (roadmap B0)

```text
PROMPT 1 — Intake and decisions (roadmap B0). No code in this prompt.

Objective: take over this research project from the handoff files, confirm you are ready to implement it, and collect every decision the build needs, in one list. The research design is final. Do not redo the research or the repository audit.

Scope: read-only, with two exceptions: (a) if the handoff files are not committed yet, commit them; (b) after my answers, update the settings statuses and the decision log. No code, no installs, no jobs.

Do:
1. Read CLAUDE.md, docs/ar/status.md, docs/ar/roadmap.md, docs/ar/protocol.md and docs/ar/datasets.md in full. Read docs/ar/research_spec.md §3–§6 and markdowns/retabsyn_repo_audit.md §3, §4 and §8.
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
   (c) ONE numbered decision list, which I will answer in one message:
       - every protocol §1 setting with status DEFAULT, with its value (including the generality settings S14–S17, S46, S56–S58, S62);
       - the Adult card values (datasets.md §1);
       - open questions Q2–Q5 (status.md §6), with the recommended answers;
       - the Phase-2 settings the batch pipeline needs before any result exists: S75 (recommend: one round only), S76 (recommend: the suggested Wilson-interval noise gate), S77 (recommend: no E), and how the tuning grid (S74) is approved (recommend: you propose it in Prompt 5, I approve it once);
       - which datasets to build cards for now (recommend: adult, diabetes_UCI, BRFSS; wilt as a pipeline check only). Their card decisions come in Prompt 3, with profiler evidence;
   (d) anything that blocks the build.
5. Wait for my answers. Then:
   - set the confirmed settings to CONFIRMED (or apply my overrides) in protocol.md §1, including S74–S77;
   - record the answers to Q2–Q5 in protocol.md §9/§11 and status.md §6;
   - record the dataset list and that the Adult card values are confirmed (the card file itself is written in Prompt 2);
   - add dated entries to the decision log in status.md §7;
   - tick B0 in status.md §5;
   - commit with the message "AR experiment: record decisions".

Verify: every statement in your report cites a file:line or a command you ran.

Deliverables: the readiness report; after my answers, the committed updates to protocol.md and status.md.

Proceed to Prompt 2 when: nothing blocks the build, and the decision list is answered.

Ask me only for: the decision list, and any discrepancy that would change the research design.
```

---

## Prompt 2 — Build: environment, generic loader, Adult data (roadmap B1)

```text
PROMPT 2 — Build: environment, generic data loader and Adult data (roadmap B1).

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/roadmap.md (B1), docs/ar/datasets.md §1, docs/ar/protocol.md §1, §2, §3, §5.2–5.3 and §13 (G1, G2, G8, G10).

Objective: a locked environment that runs vanilla A and B; a dataset-agnostic data loader driven by dataset cards; the prepared Adult data with exact counts.

Scope:
- in: environment, slurm/ar/common.sh, run/manifest/seed utilities, the Adult card, the generic loader, the G1 test, their tests, one short GPU env-check job;
- out: rule mining, flags in the vanilla scripts, model runs.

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

Deliverables: env/; slurm/ar/common.sh and slurm/ar/env_check.sbatch; configs/ar/datasets/adult.yaml; assoc/ (runs, generic data preparation) and tests/; results/ar/adult/data_manifest.json; an updated status.md.

Proceed to Prompt 3 when: every check above passes. If only the GPU job is stuck in the queue, you may start Prompt 3's CPU work. Say that you did.

Ask me only if:
- a core package would change;
- the fallback environment also fails;
- the data counts differ for a reason other than a bug in your code.
```

---

## Prompt 3 — Build: rules, metrics, profiler, and the dataset cards (roadmap B2, CPU only)

```text
PROMPT 3 — Build: rule mining, association metrics, profiler and dataset cards (roadmap B2). CPU only.

Read first: CLAUDE.md, docs/ar/status.md §2.1 and §2.5, docs/ar/protocol.md §1, §4, §7.1–7.2 and §13, docs/ar/datasets.md, reference/ar/assoc_audit.py and reference/ar/generality_checks.py.

Objective: port the reference rule pipeline and metrics into dataset-agnostic assoc/ code; prove they reproduce the REFERENCE numbers; freeze the Adult rule sets; write the profiler; settle and confirm the card of every dataset chosen in Prompt 1.

Scope:
- in: itemization, mining, validation, targets, groups, forbidden pairs, association metrics, raking, the hard filter, rejection and resampling, configs/ar/rules.yaml, the profiler, the cards, tests;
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
4. Regression: the counts must match the protocol §4.8 table exactly for every seed. Seed 0 must also match status.md §2.1 (the bins, the 112-item vocabulary, the training-side Married→Male counts). Do not read the test split here; floor values are checked in Prompt 4 through the scorer. If anything differs, check data preparation first (optionally the protocol §3.4 equivalence check), then the port.
5. Gate 1 (S29) for each Adult seed; record it in status.md.
6. Profiler (protocol §13 G5), `python -m assoc.profile --dataset <d>`:
   - Part A on the whole source file (per-column counts only); Part B on the pool only, including the SMOTE check and the token counts;
   - test it against its Adult REFERENCE output (status.md §2.1, "Generic-rule checks on Adult");
   - commit results/ar/adult/profile.md and profile.json.
7. Generality smoke (SMOKE, not results): write a DRAFT card for wilt (datasets.md §2.6, role pipeline-check); run data preparation, the profiler and seed-0 rule mining under runs/wilt/smoke/. Fix generic-code bugs, keeping every Adult check passing.
8. Cards for every dataset chosen in Prompt 1 (other than adult):
   - write each DRAFT card from datasets.md with the proposed values (a dataset not in datasets.md: see datasets.md §4);
   - run the profiler on each and commit results/ar/<d>/profile.*;
   - show me ONE numbered list covering all these datasets: every open decision in datasets.md plus any new issue the profiler flags (dependencies, near-constant columns, leakage, SMOTE values that never occur in the training rows, the context limit); for each, the evidence with its profile file, and your recommendation;
   - wait for my answers. Write the cards with my answers, status CONFIRMED. If I overrode a row-level decision (NA markers, value fixes, the target), re-run that dataset's profiler Part B and show me any column-level recommendation that changed;
   - for each CONFIRMED card: data preparation and rule mining for seeds 0–2, and Gate 1. Commit results/ar/<d>/data_manifest.json and rules/. If Gate 1 fails for a dataset, record it and mark that dataset as not runnable; do not change any threshold;
   - record the decisions in status.md §7.
9. Optional, if time allows: reproduce the STAND-IN table in status.md §2.3 (reference/ar/assoc_audit.py --demo in a temporary folder with adult-all.csv; protocol §3.4 gives its URL and sha256). Label it STAND-IN.
10. Update status.md and commit.

Verify:
- pytest passes, including the G1 test;
- the Adult regression is exact for all seeds, and Adult's Gate 1 passes;
- the profiler's Adult output matches the REFERENCE;
- the wilt smoke ran end to end;
- every chosen dataset has a CONFIRMED card, its data and rules, and a recorded Gate 1 result.

Deliverables: the assoc/ modules (including assoc/profile.py), configs/ar/rules.yaml, configs/ar/datasets/*.yaml, tests/, results/ar/<d>/ (data manifest, profile, rules) for every chosen dataset, an updated status.md.

Proceed to Prompt 4 when: every check above passes.

Ask me only for:
- the card decision list;
- a regression that cannot be made exact without changing a binding setting;
- a Gate 1 failure on Adult;
- a profiler result on Adult that differs from the REFERENCE for a reason other than a bug;
- a dataset that needs something the generic rules (protocol §13) do not cover.
```

---

## Prompt 4 — Build: model integration, sampler, scorer, Gate 2 evaluator (roadmap B3)

```text
PROMPT 4 — Build: ReTabSyn/GReaT integration, sampler, scorer and Gate 2 evaluator (roadmap B3).

Read first: CLAUDE.md, docs/ar/status.md §2.4 and §4, docs/ar/protocol.md §1, §2, §5, §6, §7, §9 and §13 (G6, G7, G9), and reference/ar/retabsyn_calibration.py (only its sample_with_order function, as a reference for order logging).

Objective: everything needed to train A and B, sample them, score the samples and evaluate Gate 2, for any dataset card.

Scope:
- in: the protocol §5.2 flags, assoc/sample.py, the augmented-frame hash helper, the full scorer (§7.1–7.6) for binary, multiclass and regression targets, floor and real-data references for every CONFIRMED dataset, the Gate 2 evaluator, two short GPU checks;
- out: Phase-2 code (Prompt 5), the batch pipelines (Prompt 6), full runs.

Do:
1. Add the protocol §5.2 flags to pretrain.py and DPOFeatureAndTarget.py, and nothing else.
   - When a flag is absent, the code must pass exactly the same arguments as before: build the extra kwargs only from flags that were given.
   - Include `git diff main -- pretrain.py DPOFeatureAndTarget.py` in your report.
2. Augmented-frame helper: reproduces the vanilla SMOTE augmentation (same call, same arguments) and hashes the result (order-invariant); test it against a direct call of smote.generate_smote_synthetic. The training wrappers record this hash in A's and B's manifests.
3. assoc/sample.py exactly as protocol §6 specifies:
   - take the columns, their order and their types from the card;
   - rebuild GReaT the way DPOFeatureAndTarget.py does;
   - compute max_length (S42) and stop if it exceeds 1,024 tokens (S46);
   - set top_k and temperature per setting, and log the effective generation config;
   - run your own seeded loop, mirroring be_great 0.0.9's _legacy_sample (do not modify be_great);
   - use the strict parser;
   - write samples.csv, order.csv, sample_stats.json, the manifest and DONE.
   Unit-test the parser and the order logging on hand-written texts, for the Adult card and for one other card.
4. assoc/score.py for protocol §7.1–7.6: association metrics, the forbidden rate, utility for all three target types (§7.3), DCR and exact copies, and sampling diagnostics.
   - Test the utility code on tiny hand-made binary, multiclass and regression tables with hand-computed expected values, including class alignment and the missing-class flag.
   - Run it on the 1,000 real training rows of every seed of every CONFIRMED dataset (the floors and the real-data references). Commit the small tables to results/ar/<d>/phase1/floor_and_real/.
   - Regression for Adult seed 0, against status.md §2.1: floor target wMAE 0.0295, exaggeration +0.0119, retention 1.015; floor held-out wMAE 0.0292; real test forbidden rate 0.63%; test-side Married→Male counts 4,149 / 3,683.
5. Gate 2 evaluator, `python -m assoc.gate2 --dataset <d>`:
   - checks the preconditions (protocol §9.1) and applies Gate 2 (protocol §9.2, with the Q2/Q3 answers from Prompt 1) mechanically;
   - recomputes every input from the saved samples in its own process;
   - writes docs/ar/<d>/gate2.md (inputs with artifact paths, each condition per seed, the verdict, the default-setting comparison, B versus A) and results/ar/<d>/gate2.json with the verdict;
   - tests: hand-made metric tables that must give each outcome (GO via (a), (b) and (c); the strongest case; STOP no problem; STOP sampler only; Mixed; a failed precondition).
6. GPU check A, the vanilla path: re-run the env-check tiny job with the MODIFIED scripts and NO new flags. It must still succeed, with the same outputs produced.
7. GPU check B, the sampler: on the env-check model, sample 200 rows in each setting. Confirm the logged generation config shows top_k 0 and 50, the parse-failure rate is reported, and the augmented-frame hash matches.
8. Update status.md and commit.

Verify:
- pytest passes, including the G1 test;
- the diff of the vanilla files is limited to the flags;
- the Adult floor regression is exact;
- GPU checks A and B pass.

Deliverables: the flagged vanilla scripts; assoc/ sampler, scorer, Gate 2 evaluator and helpers; tests/; results/ar/<d>/phase1/floor_and_real/ for every CONFIRMED dataset; an updated status.md.

Proceed to Prompt 5 when: every check above passes.

Ask me only if:
- a flag cannot be added without changing default behaviour;
- the sampler cannot mirror the vanilla generation call;
- a utility or privacy detail in protocol §7.3–7.4 is impossible as written.
```

---

## Prompt 5 — Build: Phase-2 code and the go/no-go evaluator (roadmap B4)

```text
PROMPT 5 — Build: Phase-2 code (pools, D1–D3, calibration DPO C) and the go/no-go evaluator (roadmap B4).

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/research_spec.md §5–§6, docs/ar/protocol.md §7.5, §10–§11 and §13, and reference/ar/retabsyn_calibration.py.

Objective: all Phase-2 code, tested, so that Phase 2 can run as a batch for any dataset whose Gate 2 is GO. Writing this code before any Gate 2 result was decided by the user (status.md §7); running it still requires GO.

Scope:
- in: the lever check, pools (via assoc/sample.py), D1–D3 with efficiency metrics, raking, C (pair builder, collator, trainer, the four tests), the tuning-grid runner and selection, optional E only if S77 says so, the go/no-go evaluator;
- out: full runs.

Do:
1. Lever check (protocol §10.1), `python -m assoc.lever_check --dataset <d>`. It writes results/ar/<d>/phase2/lever_check.* and exits with a distinct code when rules whose error is mainly "mix" carry most of B's gap (the batch pipeline stops there; see Prompt 6). Test it on hand-made tables.
2. D1, D2, D3 (protocol §10.3–10.5) and their efficiency metrics (§7.5). Test them, including the raking invariant (every non-stuck rule within 1e-4 of its target).
3. C: port reference/ar/retabsyn_calibration.py into assoc/calibrate.py without redesigning it: the pair builder (combine="sum"), SoftPreferenceCollator and CalibratedDPOPositiveTrainer, dataset-agnostic like the rest of assoc/. Its trainer was never executed, so these tests must pass:
   - with q = 1, the loss equals DPOUtils.DPOPositiveTrainer's loss exactly on a batch;
   - pref_prob survives TRL 0.13 preprocessing and reaches the loss;
   - a decoded tokenized pair shows ", " at the prompt/completion junction and ends with EOS;
   - a short GPU overfit run of about 20 pairs, on the env-check model, moves P(b | context) in the direction of λ.
   Apply S75 and S76 as decided in Prompt 1.
4. Tuning (S74, protocol §10.7): write the grid runner and the selection rule (lowest target-rule wMAE against the 1,000-row targets on a fresh 10,000-row model-setting sample; guard: primary utility must not fall by more than 0.01, measured on the 1,000 real training rows; never the test split or held-out rules). Propose a small grid (learning rate, epochs, batch). Ask me ONCE to approve it, then write it into configs/ar/phase2.yaml. The same grid is used for every dataset.
5. Go/no-go evaluator, `python -m assoc.gonogo --dataset <d>`: applies protocol §11 (with the Q4 answers) mechanically, recomputing its inputs from saved samples in its own process; writes docs/ar/<d>/phase2.md and results/ar/<d>/phase2/gonogo.json. Test it with hand-made tables for each verdict.
6. Update status.md and commit.

Verify: pytest passes, including the four C tests and the G1 test.

Deliverables: assoc/calibrate.py, the lever check, D1–D3, the tuning runner, the go/no-go evaluator, their tests, configs/ar/phase2.yaml with the approved grid, an updated status.md.

Proceed to Prompt 6 when: every check above passes and the grid is approved.

Ask me only for: approval of the tuning grid, or a C test that cannot pass without changing the method.
```

---

## Prompt 6 — Build: SLURM batch pipelines, end-to-end smoke, runbook, preregistration (roadmap B5)

```text
PROMPT 6 — Build: SLURM batch pipelines, end-to-end smoke tests, runbook and preregistration (roadmap B5).

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/protocol.md §2, §5, §8, §9, §10 and §13.

Objective: two batch pipelines that run any CONFIRMED dataset end to end on SLURM, proven by tiny smoke runs through SLURM, plus a runbook, so that I can run every experiment myself with a few commands.

Do:
1. Job scripts in slurm/ar/ (1 GPU each for GPU jobs; absolute paths; each job runs in its own run folder; skip if DONE exists; delete unfinished folders before a retry; write the manifest; logs inside the run folder):
   - prepare.sbatch (CPU: data and rules, if not already done), train_A.sbatch, train_B.sbatch, sample.sbatch, score.sbatch, gate2.sbatch;
   - pool.sbatch, lever.sbatch, d123.sbatch, tune.sbatch, train_C.sbatch, gonogo.sbatch (and E only if S77 says so).
2. slurm/ar/run_phase1.sh --dataset <d> [--seeds ...] [--smoke] [--dry-run]:
   - chains prepare → A (array over seeds) → B → 4 sampling tasks per seed → scoring → the Gate 2 evaluator, with --dependency=afterok;
   - refuses to run if the card is not CONFIRMED, if Gate 1 failed, or if the S46 context check fails;
   - --dry-run prints every command of the protocol §8.2 matrix with the protocol §5.3 flags;
   - --smoke only shrinks sizes (A and B 1 epoch, about 100 pairs, 200 rows per sampling setting) and writes under runs/<d>/smoke/.
3. slurm/ar/run_phase2.sh --dataset <d> [--seeds ...] [--smoke] [--dry-run]:
   - refuses to run unless results/ar/<d>/gate2.json says GO (or --smoke);
   - chains pools → lever check (the chain stops if the lever check escalates) → D1–D3 → tuning grid on seed 0 → C for all seeds with the selected setting → C samples in both settings → scoring → the go/no-go evaluator.
4. Time limits: give every job type a --time limit with a margin, estimated from the GPU checks and scaled by each dataset's row length (the profiler's token counts). Each job logs its wall time, so the limits can be tightened after the first real run.
5. End-to-end smoke through SLURM:
   - run_phase1.sh --smoke --seeds 0 for every CONFIRMED dataset; then run_phase2.sh --smoke --seeds 0 for Adult;
   - checks: every job exits 0 and has DONE and a manifest; B's trainer log shows rewards/margins increasing; parse failures logged; the generation config matches each setting; the augmented-frame hashes match; gate2.md and phase2.md are written; `git status` shows nothing written outside runs/ except files you meant to create.
   Record the results in status.md, labelled SMOKE. Do not interpret them.
6. Write docs/ar/RUNBOOK.md: the exact commands to run Phase 1 and Phase 2 for each dataset, the recommended order (Adult seed 0 first, then the rest), how to check progress and failures, how to resume, where each result appears, and what to send to Claude Code afterwards (Prompt 8).
7. Preregistration: commit protocol.md, status.md, configs/ar/* and results/ar/*/rules/*. Tag phase1-prereg-<d> for every CONFIRMED dataset whose Gate 1 passed, and push the tags with the branch.
8. Update status.md and commit.

Verify:
- pytest passes, including the G1 test;
- every dry-run prints the full matrix;
- every smoke chain completes and passes the checks above.

Deliverables: slurm/ar/*, docs/ar/RUNBOOK.md, the smoke report in status.md, the prereg tags, an updated status.md.

Ask me only if: a smoke failure needs a change to a setting, vanilla behaviour, the environment or the method; or the GPU node is unavailable for more than a day.
```

---

## Prompt 7 — Add a dataset later (roadmap BD; optional, after Prompt 6)

```text
PROMPT 7 — Add dataset <NAME> (roadmap BD). No full runs.

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/datasets.md §1, §4 and the section for <NAME> if there is one, docs/ar/protocol.md §13 and docs/ar/RUNBOOK.md.

Do:
1. Draft the card (from datasets.md, or for a new dataset from the profiler, with its file at datasets/<NAME>/source/<NAME>.csv and the target column I name), run the profiler, and commit results/ar/<NAME>/profile.*. Add a section for <NAME> to datasets.md if it has none.
2. Show me ONE numbered list of the open decisions, each with its evidence and your recommendation. Wait. Write the CONFIRMED card, re-run Part B if I overrode a row-level decision, and record the decisions in status.md §7.
3. Data preparation, rule mining for seeds 0–2, Gate 1. If Gate 1 fails, record it and stop.
4. run_phase1.sh --dataset <NAME> --smoke --seeds 0, with the Prompt 6 smoke checks (SMOKE).
5. Commit the card and rules, tag phase1-prereg-<NAME>, push, add <NAME> to RUNBOOK.md and status.md, and commit.

Code changes: bug fixes only, each with a test, and every Adult REFERENCE check must still pass. If <NAME> needs a new card field or a change to a rule, metric or threshold, stop and ask.

Ask me only for: the card decisions, a Gate 1 failure, or a blocker.
```

---

## Prompt 8 — After the batch runs: audit and report (roadmap R)

```text
PROMPT 8 — Audit the finished runs and write the report (roadmap R).

Read first: CLAUDE.md, docs/ar/status.md, docs/ar/RUNBOOK.md, docs/ar/protocol.md §9–§13, docs/ar/research_spec.md §3, and every docs/ar/*/gate2.md and docs/ar/*/phase2.md.

Objective: verify that the batch runs succeeded and give an honest, reproducible report in which every number traces to an artifact.

Do:
1. Inventory, per dataset: every run folder the results use, with its DONE and manifest status (the CLAUDE.md success rule), git commit, card hash, config hash and env lock hash; each table's row count (exactly 10,000). List anything missing or failed and stop if a result depends on it.
2. Re-run each dataset's Gate 2 evaluator and, where Phase 2 ran, the go/no-go evaluator, in a fresh process; confirm the verdicts and numbers match what the pipelines wrote. If available, have a fresh subagent that has not seen your work check the claims against the artifacts.
3. Reproducibility: re-run the scorer end to end from the saved samples; re-run rule mining for seed 0 of each dataset and compare with results/ar/<d>/rules/s0/; state the floating-point tolerance.
4. Write docs/ar/report.md:
   - the question and hypotheses, quoted from research_spec.md §3 without changes;
   - exactly what was run, per dataset: the matrix, the settings with their S-IDs, the CONFIRMED card and its decisions, the env lock hash, commits and tags;
   - one results section per dataset (per seed and mean ± SD, every number labelled ACTUAL with its artifact path), and a cross-dataset summary (protocol §12). Never pool metrics across datasets, and never claim a result from one dataset for another;
   - REFERENCE, TOY and STAND-IN evidence in a separate, labelled section;
   - each dataset's Gate 2 outcome and, where Phase 2 ran, its go/no-go outcome;
   - a claims table (shown / not shown), deviations with their decision-log entries, limitations, and exact commands to reproduce everything.
   Figures go in results/ar/<d>/figures/ and results/ar/figures/.
5. Final status.md update, commit, tag ar-report-v1.

Ask me only if: a run failed and must be re-run, a verdict is "Mixed", the lever check escalated, a claim cannot be reproduced, or the report would have to state something the artifacts do not support.
```
