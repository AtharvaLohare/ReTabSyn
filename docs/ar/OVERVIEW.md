# Architecture overview: what this experiment is and how the pieces fit

Written for the owner of the repository. It explains ideas and structure, not code.
Companion documents: `research_spec.md` (why), `protocol.md` (exactly what to run),
`status.md` (evidence and decisions), `datasets.md` (dataset cards), `RUNBOOK.md` (how to launch).

Every number quoted here is labelled the way `CLAUDE.md` requires:
**REFERENCE** (computed before the handoff, in the Claude web sandbox),
**ACTUAL** (produced by our own code on this cluster) or **NOT RUN**.
No model result exists yet: the real Adult Phase-1 run is the first one, and it is in progress.

---

## 1. The research question in five lines

1. Real tables carry *soft* value-level associations: in Adult's test split, 88.8% of
   married-civ-spouse rows are male (REFERENCE), and the remaining 11.2% are wives — real exceptions.
2. A good synthetic table should say *about 89%*: not 100% (exceptions erased), not 70% (association weakened).
3. **Question 1 (audit):** do GReaT (A) and ReTabSyn's DPO stage (B) keep that strength, or do they
   drift away from it by more than the noise of a 1,000-row training sample?
4. **Question 2 (method):** if they drift, can a second DPO stage (C) pull the confidences back to the
   right level without killing the exceptions — better or cheaper than fixing the samples afterwards?
5. Everything else in the repository exists to make those two questions answerable with numbers nobody can tune after seeing them.

---

## 2. One picture of the whole system

```
┌─ OUR DATA PREP ──────────────────────────────────────────────────────────── assoc/ ─┐
│ adult.zip ─► clean 45,222 rows ─► TEST SPLIT 9,045 rows  (sealed: only the scorer    │
│                      │                                    may ever read it)         │
│                      └─► pool 36,177 ─► 1,000 TRAINING ROWS ─► 500 mine / 500 val   │
└───────────┬────────────────────────────────────────────────────┬────────────────────┘
            │ 1,000 rows (as a CSV)                              │ 500 + 500 rows
            │                                                    ▼
            │                        ┌─ OUR RULE MINING ─────────────────── assoc/ ─┐
            │                        │ rows ─► items ("col=value", numbers binned)  │
            │                        │ FP-growth ─► candidates ─► Fisher + Holm on  │
            │                        │ the validation half ─► validated rules       │
            │                        │ targets t_k from all 1,000 rows; hard/soft;  │
            │                        │ target vs held-out; forbidden pairs          │
            │                        └───────────┬──────────────────────────────────┘
            │                                    │ rule set (committed JSON)
            ▼                                    │
┌─ ORIGINAL ReTabSyn (protected, unchanged) ─┐   │
│ 1,000 real rows + 5,000 SMOTE rows         │   │
│            │                               │   │
│            ▼                               │   │
│   A = GReaT: GPT-2 fine-tuned on rows      │   │
│       written as "col is value, ..."       │   │
│       in a random column order             │   │
│            │ weights                       │   │
│            ▼                               │   │
│   B = ReTabSyn DPO: Type I/II pairs,       │   │
│       DPO-Positive loss                    │   │
└────────────┬───────────────────────────────┘   │
             │ model weights (A, B)              │
             ▼                                   │
┌─ OUR SAMPLER ───────────────────────── assoc/ ─┐
│ 10,000 parsed rows per table, two settings:    │
│   model   (temperature 1.0, top-k off)         │
│   default (temperature 0.7, top-k 50)          │
│ strict parser; logs which column came when     │
└────────────┬───────────────────────────────────┘
             │ synthetic tables (4 per seed in Phase 1)
             ▼                                   │ rules + targets
┌─ OUR SCORER ────────────────────────── assoc/ ─┴──────────────────────────────────────┐
│ rule confidence on the table  vs  confidence on the TEST SPLIT  (the truth)           │
│ ─► wMAE, exaggeration, exception retention, hardening, forbidden-pair rate            │
│ + utility (6 classifiers, AUROC), privacy (DCR, exact copies), fidelity, diagnostics  │
│ The FLOOR = the same metrics for the 1,000 real rows themselves                       │
└────────────┬──────────────────────────────────────────────────────────────────────────┘
             │ metrics (JSON)
             ▼
   ┌─ GATE 2 ─ fixed thresholds, written down before results ─┐
   │ STOP (no problem) · STOP (sampler only) · Mixed · GO     │
   └────────────┬─────────────────────────────────────────────┘
                │ GO only
                ▼
┌─ PHASE 2 ─────────────────────────────────────────────────────── assoc/ ─┐
│ lever check  (is the error even movable by editing this column?)         │
│ 30,000-row pool from B ─► RAKING ─► one correction λ per rule            │
│   C  = calibration DPO: soft-label pairs, frozen B as the reference      │
│   D1 = hard filter | D2 = rake + reject | D3 = rake + resample           │
└────────────┬────────────────────────────────────────────────────────────┘
             │ C's tables + D1–D3 tables ─► OUR SCORER again
             ▼
   ┌─ GO / NO-GO ─► report (docs/ar/report.md) ─┐
   │ Promising · DPO adds little · Abandon      │
   └────────────────────────────────────────────┘

Wrapped around all of it: OUR SLURM PIPELINES (slurm/ar/) — one command per phase,
submits every job in order, and refuses to start if a precondition fails.
```

What flows where, in words: **rows** go from data prep into the original ReTabSyn and into rule
mining; **a rule set** goes from mining into the scorer and into Phase 2; **model weights** go from
ReTabSyn into our sampler; **synthetic tables** go from the sampler into the scorer; **metrics** go
into the gates; **verdicts** go to you.

---

## 3. What is original ReTabSyn, and what we added

| Original ReTabSyn (we protect it) | Ours (new code) |
|---|---|
| **A = GReaT**: fine-tunes GPT-2 on serialized rows, random column order, so it can generate columns in any order | **Data preparation**: one generic loader driven by a dataset card; makes the sealed test split and the 1,000-row training sample |
| **SMOTE augmentation**: adds 5,000 synthetic rows to the 1,000 real ones before training | **Rule mining**: the transaction view, FP-growth, holdout validation, frozen targets, hard/soft and target/held-out split, forbidden pairs |
| **B = ReTabSyn DPO**: builds Type I pairs (swap the label) and Type II pairs (perturb one column of a correlated pair), then trains with the DPO-Positive loss | **Sampler**: our own generation loop, seeded, counts every failure, logs generation order, and offers the two sampling settings |
| **Its own sampler** (temperature 0.7, top-k 50) and its own evaluation | **Scorer**: all association metrics plus utility, privacy and fidelity; the only part allowed to read the test split |
| | **Gates and evaluators**: Gate 1, Gate 2, the go/no-go — each a plain function of the metrics, so it can be tested before any result exists |
| | **Phase 2 method C** (calibration DPO) and **baselines D1–D3** (post-hoc fixes) |
| | **Run machinery**: SLURM pipelines, manifests, `DONE` markers, time limits, chain checkers, tests |

### The few small changes we made to the original, and why

| Change | In plain words | Why |
|---|---|---|
| Extra command-line flags (training seed, learning rate, batch size, checkpoint policy, pair-split seed, skip the final sample) | Each flag is optional; with none given, the old code passes exactly the same arguments as before | The original hard-codes seed 42 and leaves the learning rate at a library default; we need reproducibility and the paper's settings, without rewriting the file |
| The **degenerate-perturbation guard** (the "capital-gain guard") | When a column offers nothing to perturb to, leave that column alone for that pair instead of crashing | `capital-gain` and `capital-loss` are over 90% zeros, so their quantile bins collapse to one bin and the original pair builder crashes on *every* Adult seed, before any training. Without the guard there is no model B at all. It is recorded as a **deviation**, defaults to off, and every run logs how often it fired |
| The **memory split** (per-device batch 32 with 2 accumulation steps) | Same optimiser step, half the peak GPU memory | DPO keeps four forward passes per step; GPT-2's wide output layer at batch 64 does not fit beside another user's job on the shared 32 GB V100. The effective batch stays 64, so the setting is unchanged |
| Nothing else | The known oddities of the original ("quirks") are **kept, not fixed** | B must stay the honest vanilla baseline. Fixing its quirks would mean comparing our method against something that is not ReTabSyn |

---

## 4. The main building blocks

**Dataset cards** (`configs/ar/datasets/`). One small file per dataset holds everything
dataset-specific: file names and hashes, column order and types, the target, columns excluded from
rule mining, the split sizes, and the counts the loader must reproduce. The rest of the code
contains no dataset name, column or value, and a test enforces that. This is what makes "one
codebase, every dataset" true rather than aspirational.

**Data preparation** (`assoc/`). Reads the raw archive, cleans it exactly as specified, cuts off the
test split once and for all, draws the 1,000 training rows for a seed and splits them into a mining
half and a validation half. It exists so that no later step can quietly reshape the data, and so
every count can be checked against the card.

**Profiler** (`assoc/`). Looks at a new dataset column by column and reports what a human needs in
order to fill in a card: odd codes, near-constant columns, columns that determine each other,
possible leakage, whether SMOTE would invent impossible values, and how long a serialized row is.
It decides nothing by itself; it produces evidence for your decisions.

**Rule mining** (`assoc/`). Turns rows into sets of items, bins the numeric columns once and freezes
those bins, mines frequent patterns on the mining half, keeps only rules that survive a
significance test with a multiple-comparison correction on the *validation* half, and then fixes
each rule's target confidence on all 1,000 training rows. It also finds "forbidden pairs" — value
combinations that should essentially never occur.

**Sampler** (`assoc/`). Rebuilds the generator the same way the original does, applies one of the
two sampling settings, generates until it has the requested number of *parseable* rows, and records
every failure with a reason and an example. It exists because the original sampler drops bad rows
silently and is unseeded, which would make the audit unmeasurable.

**Scorer** (`assoc/`). The measuring instrument: for each rule it compares the synthetic table's
confidence with the test split's, and reduces that to a handful of numbers; it also computes
utility, privacy and fidelity. It is deliberately the *only* module that may open the test file, and
a test checks that no other module even mentions it.

**Gate evaluators** (`assoc/`). Gate 1, Gate 2 and the go/no-go are each a pure decision function
plus a report writer. Because they are separate from the runs, every possible verdict was tested on
hand-made tables long before any real result existed — so no threshold can be bent later.

**Phase-2 method C and baselines D1–D3** (`assoc/`). C builds the calibration pairs, trains from B
with a frozen copy of B as the reference, and re-measures once. D1 filters impossible rows, D2
reweights and rejects, D3 reweights and resamples. The baselines exist so that "DPO helped" has to
beat the cheap alternatives, not just the untouched model.

**Run machinery** (`assoc/`, `slurm/ar/`, `tests/`). Each entry point seeds everything, writes a
manifest (commit, command line, input hashes, versions, node, row counts) and writes a `DONE` marker
last; a folder with `DONE` is never recomputed, and an unfinished one is deleted before a retry. Two
pipeline scripts submit a whole phase in dependency order, refuse to run on an unconfirmed card or a
failed gate, and can print the entire plan without submitting anything. Over 500 tests guard all of it.

---

## 5. The journey of the experiment

```
 Gate 1          Phase 1                  Gate 2         Phase 2              Go / no-go      Report
 (rules          A, B, 4 tables/seed,     verdict        lever, pool,         verdict         one section
  usable?)  ──►  scored vs test split ──► you read ──►   C, D1–D3, scored ──► you read   ──►  per dataset
```

**Step 0 — rules, then Gate 1.** Mine Adult's rules at seeds 0, 1, 2. Gate 1 asks only "is there
enough soft structure to study?" — at least 20 validated soft rules with a target between 0.6 and
0.97. Adult passes with 103 / 105 / 102 (ACTUAL). At seed 0 this leaves 108 soft rules, of which 67
are *target* rules and 41 are *held-out* (ACTUAL, matching REFERENCE exactly). Among them:
married-civ-spouse → male, with a frozen target of 0.867 from the 1,000 rows.
*Produces:* a committed rule set per seed.

**Step 1 — Phase 1, the audit.** Per seed: train A, then train B from A, then draw four tables of
10,000 rows (A and B × model and default setting), then score everything against the test split.
*Produces:* the four tables, their metrics, and the floor. For Adult seed 0 the floor is wMAE 0.030
with exaggeration +0.012 on target rules (ACTUAL on real rows, no model).

**Step 2 — Gate 2.** A mechanical reading of B's target-rule metrics in the model setting, against
the floor, in all three seeds. GO if B's error exceeds the floor by a clear margin, or its
exaggeration is consistently away from the floor, or exceptions are being lost or inflated. Separate
verdicts exist for "no problem" and for "it is only the sampler". *Produces:* `docs/ar/adult/gate2.md`
and a stop: you decide whether Phase 2 runs.

**Step 3 — Phase 2, only on GO.** First the lever check: for each rule, ask whether its error can be
moved at all by editing the consequent column. Then draw a 30,000-row pool from B, rake it to get one
correction per rule, train C, and run D1–D3 on the same pool. Score C and the baselines.
*Produces:* C's tables, the baseline tables, efficiency numbers, all metrics.

**Step 4 — go/no-go.** C must close at least half of B's gap to the floor, keep exceptions in
range, not lose utility or privacy, and beat the post-hoc baselines on cost or on held-out rules.
*Produces:* `docs/ar/adult/phase2.md` and another stop.

**Step 5 — report.** Every run re-verified, every evaluator re-run in a fresh process, one section
per dataset, a claims table saying what is and is not shown, and the deviations listed.
*Produces:* `docs/ar/report.md`, tagged.

Where we are today: the build is finished and smoke-tested end to end; Adult's real Phase-1 run is
under way (seed 0: A and B trained, three of four tables drawn). Gate 2 and everything after it are
**NOT RUN**.

---

## 6. The key ideas

**The floor.** The 1,000 real training rows are themselves scored against the test split. They do not
get the rules exactly right either — the rules were *chosen* for looking strong in those rows, and
1,000 rows carry noise. So the floor, not zero, is the standard: no model trained on those rows
should be expected to beat it, and every judgement is "how far above the floor".

**wMAE.** The average distance between a rule's synthetic confidence and its true test-split
confidence, weighted by how many test rows the rule actually covers. The weighting stops a rule that
describes 1% of the data from counting as much as one that describes half of it. One number per table
per rule group.

**Exaggeration.** wMAE says *how far off*; exaggeration says *in which direction*, with a sign
convention that makes "+" mean "the association is stronger in the synthetic table than in reality"
for both positive and negative associations. A model that over-sharpens shows a consistent plus; a
model that washes structure out shows a consistent minus.

**Exception retention.** Of the exceptions that really exist (the 11.2% wives), what share survives?
It is the ratio of the synthetic exception rate to the real one, taken as a median over the rules in
a sensible window. 1.0 is right, 0.2 means four fifths of the exceptions were erased, 2.0 means they
were invented. It is the safeguard against "fixing" calibration by turning soft rules into hard ones.

**Model setting versus default setting.** The same model sampled two ways: at temperature 1.0 with no
truncation (what the model actually believes) and at the original's own temperature 0.7 with top-k
50 (what the original ships). Temperature alone sharpens a true 0.90 into 0.958, so the two settings
can disagree about whether anything is wrong. The audit judges the *model* setting and reports the
default alongside; otherwise we would be studying a sampler knob.

**Target versus held-out rules.** The soft rules are split by consequent column: target rules may
receive training pairs or weights, held-out rules never do. They are not unseen data — the generator
trained on the same rows — so held-out rules answer a narrower, honest question: when we push the
rules we aimed at, do the rules we did not aim at move too, and in which direction?

**The lever check.** For many rules, another column almost settles the consequent: for
married → male, `relationship` fixes `sex` in 98% of the region (REFERENCE; 30 of 67 rules at seed 0
have such a column). Then the rule's confidence is mostly the *mix* of husbands and wives, and
editing the `sex` column cannot move it. Phase 2 therefore measures first whether the error lives
inside the strata or in the mix, and stops to ask if it is mostly the mix. It prevents us from
training hard against a lever that is not connected to anything.

**Why C uses soft labels instead of 90/10 pairs.** The obvious idea — feed 90% of pairs preferring
the majority value and 10% preferring the exception — overshoots badly, because DPO does not learn a
probability; it learns a *shift* in log-odds on top of what the reference model already knows. So the
reference model's knowledge gets counted twice and then multiplied by 1/β, which at β = 0.1 means
multiplying the odds by about 3.5 billion: the soft rule becomes hard. Instead, C measures the gap
between the model's current confidence and the target, converts just that gap into one soft label per
context, and lands on the target for any β. In the toy check, soft labels hit 0.900000 in all six
settings while 90/10 pairs landed between 0.95 and 1.00 (TOY).

---

## 7. The gates and safeguards, and what each is for

| Safeguard | What it does | Why it exists |
|---|---|---|
| **Gate 1** | Needs ≥ 20 validated soft rules with targets in [0.6, 0.97], per seed | If a dataset has no soft structure at 1,000 rows, there is nothing to calibrate, and any later metric would be noise. Adult passed; diabetes_UCI and BRFSS failed and were stopped and reported rather than re-tuned (ACTUAL) |
| **Gate 2** | Mechanically decides whether A/B really are miscalibrated, in all three seeds, against the floor | It makes "the model is miscalibrated" a decision with thresholds instead of an impression. It can also come out "no problem" or "only the sampler" — a null result is a result |
| **Go/no-go** | Decides whether C is worth anything: enough of the gap closed, exceptions kept, utility and privacy intact, and better than the cheap post-hoc fixes | Stops us from declaring victory on the one metric we optimised, and forces the comparison against raking, which is a strong baseline |
| **The prereg tag** | A git tag fixing the protocol, thresholds, configs and rule sets *before* the first real result | Thresholds decided after seeing results are not thresholds. The tag is the proof of the order of events |
| **The sealed test split** | Only the scorer reads it. Rule selection, targets, tuning and pair building never do; C is tuned against the 1,000-row targets and the real training rows | Otherwise the "truth" we measure against would have leaked into the thing being measured, and every number would be optimistic |
| **`DONE` + manifest discipline** | A run counts as successful only with a `DONE` marker, a manifest, the expected outputs with the expected row counts, and a clean log | Partial runs are the easiest way to publish a wrong number |
| **Labelled numbers** | Everything is tagged ACTUAL / REFERENCE / TOY / STAND-IN / SMOKE / NOT RUN | So that a smoke-test number can never be read as a model result |

---

## 8. Decisions we made, and why (one line each)

- **Adult only, for now.** diabetes_UCI and BRFSS failed Gate 1 at 1,000 rows; the threshold was fixed in advance, so they are reported as findings instead of being re-tuned.
- **Adult keeps all 15 UCI columns.** The authors' own prepared file silently drops three; we use the raw archive so the data is exactly specified by a hash.
- **mlxtend 0.23.4** for the mining library: the newest version installable on this Python, and its equivalence is *measured* — the rule counts reproduce exactly on all three seeds — not assumed.
- **The capital-gain guard.** Without it the original pair builder crashes on every Adult seed before training starts; the guard is off by default, is recorded as a deviation, and its firings are logged in every run.
- **The memory split.** Batch 32 with two accumulation steps keeps the paper's effective batch of 64 while fitting on a shared V100.
- **Keep the original's quirks.** B must be the real ReTabSyn baseline; fixing its oddities would make the comparison meaningless. They are documented instead.
- **Calibration, not enforcement.** Soft rules stay soft: we aim at the right percentage, not at 100%.
- **One round of C only, with a noise gate.** A rule whose measured confidence is already inside its own 1,000-row confidence interval is skipped, so C does not chase sampling noise.
- **Post-hoc baselines are mandatory.** If raking a sample afterwards does the same job cheaply, that is the finding.
- **Build everything, then batch.** All code, tests and smoke runs first; full experiments launched from the runbook afterwards.

---

## 9. Where things are

```
docs/ar/            this overview, research_spec, protocol, roadmap, status, datasets, RUNBOOK
                    per dataset: docs/ar/adult/gate2.md and phase2.md   ← the two verdicts
                    docs/ar/report.md                                    ← the final report
assoc/              all our Python: data prep, profiler, mining, sampler, scorer, gates, C, D1–D3
configs/ar/         rule and Phase-2 settings; configs/ar/datasets/ holds the dataset cards
slurm/ar/           job scripts and the two pipeline commands (run_phase1.sh, run_phase2.sh)
tests/              the test suite (over 500 tests), including the Adult regressions
reference/ar/       read-only provenance: the original sandbox scripts the code was ported from
markdowns/          the repository audit (read-only)
results/ar/adult/   COMMITTED small outputs: data_manifest.json, profile.*, rules/, phase1/,
                    phase2/, figures/   ← your numbers and plots live here
runs/               git-ignored and large: data, checkpoints, samples, pools, logs
                    runs/adult/phase1/s0/...  models and tables;  runs/adult/logs/  job logs
```

**Where your results appear:** small tables, rule sets and figures under `results/ar/adult/`; the two
verdict documents and the report under `docs/ar/`; everything bulky (models, 10,000-row tables, logs)
under `runs/`, which is never committed.

---

## 10. Five questions your professor will probably ask

**"Isn't 'the test split is the truth' circular, since the rules came from the training rows?"**
No, and that is why the floor exists. Rules are selected on the training rows, so their training
confidences are optimistic; we therefore never compare a model against zero error, only against what
those same 1,000 real rows achieve on the test split. Exaggeration is also measured relative to the
floor, so a model that merely copies the training rows cannot look good.

**"Why not just filter or reweight the generated rows afterwards?"**
That is exactly baselines D2 and D3, and they are strong: in a stand-in test, raking reached the floor
on target rules — but only at roughly 8% acceptance or with 18% duplicate rows (STAND-IN). The claim
C has to earn is that training the correction into the model is cheaper, or generalises better to
rules we never aimed at.

**"Why DPO with soft labels rather than frequency-matched pairs?"**
Because DPO shifts log-odds relative to a reference model rather than learning a probability. Pairs in
a 90/10 ratio double-count what the model already knows and then scale it by 1/β, which turns a soft
rule hard. The residual soft label encodes only the measured gap, and lands on the target for any β
(TOY evidence).

**"How do I know you did not move the thresholds after seeing results?"**
Every threshold, both gates and the go/no-go are in the protocol and in a git tag made before the
first real run, and each evaluator was tested on hand-made tables through all of its possible
verdicts while no result existed. The decision log records every change with a date and who made it.

**"Two of your three datasets dropped out — isn't the study weaker?"**
It is narrower and honest. Gate 1 was fixed in advance, and both datasets failed it at 1,000 training
rows: the medication and survey columns carry almost no soft pairwise structure at that size
(ACTUAL). That is itself a finding about where this method can apply, and the alternative — raising
the training size after seeing the gate fail — would have made every later number adaptive.
