# Roadmap: phases, deliverables, completion criteria

Each phase maps to one Claude Code prompt in `prompts.md`. Work only on the phase your current prompt names.
- Procedures and settings: `protocol.md`. Generic rules for all datasets: `protocol.md` §13.
- Ticks and evidence: `status.md` §5.

**Order.**
1. Adult, the reference dataset, goes through R0–R5 (Gate 2).
2. After Adult's R5, further datasets go through RD, one at a time, in the order the user picks (`datasets.md` §3).
3. Any dataset whose Gate 2 the user confirms as GO goes through R6.
4. R7 reports on every dataset that was run.

`<d>` below is the dataset name; R1–R5 use `adult`.

## R0 — Intake and confirmation (Prompt 1)

**Goal:** take over from the handoff without restarting the research.

**Tasks:**
- read the handoff;
- verify the repo state and file hashes;
- spot-check the code facts the protocol relies on;
- list in one confirmation list for the user:
  - every DEFAULT setting (Q1), including the generality settings S14–S17, S46, S56–S58 and S62;
  - the Adult card (`datasets.md` §1);
  - open questions Q2–Q5;
- record the answers.

**Deliverables:** a readiness report (in chat); updated `protocol.md` §1 statuses and `status.md` §7, committed.

**Done when:**
- no discrepancy blocks R1;
- every DEFAULT setting is CONFIRMED or overridden.

**Wait for the user:** yes, for the confirmation list.

## R1 — Environment and data (Prompt 2)

**Goal:** a locked environment that runs vanilla A and B, the generic data loader, and the prepared Adult data.

**Tasks:**
- the `retabsyn_ar` clone, the three additions and the lock file;
- `slurm/ar/common.sh`;
- run, manifest and seed utilities;
- the Adult card, `configs/ar/datasets/adult.yaml` (CONFIRMED);
- the generic loader (protocol §13 G2), supporting every card field in `datasets.md` §1, run on the Adult card (protocol §3);
- the G1 test: no dataset-specific values in `assoc/` or `slurm/ar/`;
- the env-check GPU job: a tiny vanilla A and B run, with the flags absent;
- removal of stale `__pycache__/` and `.pytest_cache/`.

**Deliverables:**
- `env/requirements.lock.txt` and the freeze diff;
- `slurm/ar/common.sh` and `slurm/ar/env_check.sbatch`;
- `assoc/` (runs, data);
- `configs/ar/datasets/adult.yaml`;
- `tests/`;
- `results/ar/adult/data_manifest.json`.

**Done when:**
- the data counts match protocol §3.3 exactly;
- the env-check job meets the CLAUDE.md success rule;
- pytest passes, including the G1 test.

**If blocked:**
- If the GPU queue is unavailable, finish the CPU tasks and start R2.
- If the env check fails inside TRL or datasets, apply the S80 fallback and report it.

## R2 — Rules, association metrics and profiler (Prompt 3, CPU)

**Goal:** a ported, tested, dataset-agnostic rule pipeline that reproduces the REFERENCE numbers; frozen Adult rule sets; the profiler; proof that the code runs on other cards.

**Tasks:**
- port `reference/ar/assoc_audit.py` (itemize, rules, forbidden pairs, metrics, raking, filters, resampling), tests first, taking every dataset value from the card;
- equivalence tests against the reference functions;
- run Adult seeds 0–2 and Gate 1;
- the profiler (protocol §13 G5), checked against its Adult REFERENCE output;
- the generality smoke: data preparation, profiler and seed-0 rule mining on the wilt and diabetes_UCI DRAFT cards (SMOKE, not results).

**Deliverables:**
- the `assoc/` modules, including `assoc/profile.py`;
- `configs/ar/rules.yaml`;
- `results/ar/adult/rules/s{0,1,2}/` and `results/ar/adult/profile.*`;
- the DRAFT cards for wilt and diabetes_UCI;
- the tests.

**Done when:**
- the protocol §4.8 table is matched exactly for every seed;
- Gate 1 passes for all seeds;
- the profiler's Adult output matches protocol §13 G5;
- the generality smoke runs end to end on both DRAFT cards;
- pytest passes.

## R3 — ReTabSyn/GReaT integration (Prompt 4)

**Goal:** everything needed to train, sample and score any dataset, ready for the cluster.

**Tasks:**
- the protocol §5.2 flags, with the diff limited to them;
- `assoc/sample.py` (protocol §6), including the S46 context check;
- the augmented-frame hash helper;
- the scorer (protocol §7.1–7.6) for binary, multiclass and regression targets;
- the floor and real-data references for each Adult seed;
- the job scripts and `submit_phase1.sh --dataset <d>` with `--dry-run`;
- short GPU checks: the vanilla path, and the sampler in both settings.

**Deliverables:**
- flags in `pretrain.py` and `DPOFeatureAndTarget.py`;
- `assoc/sample.py` and `assoc/score.py`;
- `slurm/ar/*.sbatch`;
- `results/ar/adult/phase1/floor_and_real/`;
- the tests, including scorer tests on tiny multiclass and regression tables.

**Done when:**
- all tests pass;
- the seed-0 floor and test-side counts match `status.md` §2.1;
- the dry-run lists the full Phase-1 matrix (protocol §8.2) for Adult;
- both GPU checks pass.

## R4 — Smoke test, preregistration, seed-0 timing (Prompt 5)

**Goal:** the real-model chain works; the plan is frozen; Adult seed 0 is complete.

**Tasks:**
- the smoke run through SLURM, with tiny sizes;
- the checks in protocol §5.4 and §6;
- settle Q2–Q5 with the user, then tag `phase1-prereg-adult`;
- the seed-0 full chain;
- set `--time` for each job type.

**Deliverables:**
- the smoke report (in `status.md`, labelled SMOKE);
- the tag;
- the seed-0 artifacts;
- the updated job scripts.

**Done when:**
- the smoke checks pass;
- the tag exists;
- every seed-0 job meets the success rule, and every table has exactly 10,000 rows.

**Wait for the user:** only for Q2–Q5, if they are not yet answered.

## R5 — Phase 1 experiments and Gate 2 (Prompt 6)

**Goal:** answer RQ1 on Adult, and give the Gate 2 verdict.

**Tasks:**
- seeds 1–2, plus the optional B_lib run;
- verification of every run;
- scoring of everything;
- plots;
- the preconditions (protocol §9.1);
- the Gate 2 verdict (protocol §9.2), written up in `docs/ar/adult/gate2.md`.

**Deliverables:** `results/ar/adult/phase1/`, `docs/ar/adult/gate2.md`.

**Done when:**
- all 12 tables are verified;
- the Gate 2 inputs are recomputed independently and match;
- the verdict is written.

**Wait for the user:** yes. The user confirms the verdict and picks the next step: R6 for Adult (only after GO), RD for another dataset, or R7.

## RD — Add a dataset (Prompt 9; repeat once per dataset)

**Goal:** Phase 1 and Gate 2 on another dataset, with the unchanged code.

**Tasks:**
- the DRAFT card from `datasets.md`, and the profiler run (protocol §13 G5);
- one list of the card's open decisions, with the profiler evidence and a recommendation each; the user answers;
- the CONFIRMED card, committed, with the decisions in `status.md` §7;
- data preparation, rule mining for seeds 0–2, and Gate 1;
- the smoke run;
- preregistration: tag `phase1-prereg-<d>`;
- the full Phase-1 matrix, seed 0 first as the timing run;
- scoring, the preconditions, and Gate 2 in `docs/ar/<d>/gate2.md`.

**Deliverables:** `configs/ar/datasets/<d>.yaml` (CONFIRMED), `results/ar/<d>/` (data manifest, profile, rules, phase1), `docs/ar/<d>/gate2.md`, the tag.

**Done when:** the Gate 2 verdict for `<d>` is written with independently recomputed inputs, or a Gate 1 failure is reported.

**Wait for the user:**
- yes, for the card decisions;
- yes, if Gate 1 fails;
- yes, for the Gate 2 verdict.

**Code changes:** bug fixes only, each with a test, keeping every Adult REFERENCE check passing. A needed new card field or a change to a rule or metric is a stop-and-ask.

## R6 — Phase 2: baselines and calibration DPO (Prompt 7; per dataset, only after GO)

**Goal:** answer RQ2 and RQ3 for that dataset.

**Tasks:**
- the lever check (protocol §10.1); escalate if the error sits in the mix;
- pools;
- D1–D3;
- the C port and its four tests (the first time only);
- the tuning grid (approval needed);
- C for all seeds;
- optional E;
- scoring;
- the go/no-go (protocol §11), written up in `docs/ar/<d>/phase2.md`.

**Deliverables:** `assoc/calibrate.py` and its tests, `results/ar/<d>/phase2/`, `docs/ar/<d>/phase2.md`.

**Done when:** the go/no-go verdict is written, with independently recomputed inputs.

**Wait for the user:**
- yes, for the lever-check escalation;
- yes, for approval of the tuning grid;
- yes, for the verdict.

## R7 — Results audit and report (Prompt 8)

**Goal:** a reproducible report, covering every dataset run, in which every number traces to an artifact.

**Tasks:**
- an inventory of runs, per dataset;
- an audit of every claim against the artifacts, using a fresh subagent if available;
- re-scoring from the saved samples;
- a re-run of one cheap step;
- `docs/ar/report.md`, with one section per dataset and a cross-dataset summary (protocol §12);
- a final `status.md` update;
- the tag `ar-report-v1`.

**Done when:** the claim audit finds no unexplained mismatch.
