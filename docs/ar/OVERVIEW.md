# Overview: what we added to ReTabSyn, in plain terms

For someone who already knows ReTabSyn. Written generically: `<dataset>` is any dataset,
`<N>` is the training size (1,000 here). Details live in `protocol.md`; evidence in `status.md`.

## 1. The whole idea in one paragraph

ReTabSyn is unchanged. Around it we add a measuring instrument and one new training stage.
The instrument asks a single question: a real table says "about 89% of rows with X also have Y" —
does the synthetic table still say about 89%, or does it say 100% (exceptions erased) or 70%
(association washed out)? Phase 1 measures that for a generator and for its DPO stage. If they are
wrong, Phase 2 adds a second DPO stage that pulls those percentages back to the right level, and
compares it against simply fixing the samples afterwards.

## 2. The pipeline, start to finish

```
<dataset>  ──►  ① PREPARE            ──►  ② MINE RULES
                test split (sealed)        on the mining half, validated on the other half
                <N> training rows          ─► rule set with a frozen target % per rule
                split in half                   │
                   │                       GATE 1 : >=20 soft rules with confidence
                   │                            │        in [0.6, 0.97], every seed?
                   │                            │   no ──► stop this dataset, report it
                   ▼                            │ yes   (no GPU work is done)
            ReTabSyn, untouched                 │
            A = GReaT   (+ SMOTE rows)          │
            B = A + ReTabSyn's DPO              │
                   │ weights                    │
                   ▼                            │
                ③ SAMPLE  ─► 4 tables per seed: {A,B} × {model setting, default setting}
                   │                            │
                   ▼                            ▼
                ④ SCORE   ──  compares each rule's % in the table
                              with its % in the TEST SPLIT (the truth)
                   │
                   ▼
              GATE 2 :  is B actually miscalibrated?   ── no ──► stop, report the null result
                   │ yes (GO)
                   ▼
              PHASE 2 :  C  = new DPO stage that calibrates the rules
                         D1/D2/D3 = fix the samples afterwards instead (the baselines)
                   │  both scored by ④ again
                   ▼
              GO / NO-GO  ──►  report
```

Five things flow between the boxes: **rows** (① → ReTabSyn and ②), **a rule set** (② → ④ and Phase 2),
**model weights** (ReTabSyn → ③), **tables** (③ → ④), **metrics** (④ → the gates).

## 3. The four added stages

| # | Stage | What it does | Why it is not ReTabSyn's own code |
|---|---|---|---|
| ① | **Prepare** | Seals a test split, draws `<N>` training rows per seed, halves them (§10) | ReTabSyn has no sealed test split and no mining/validation halves |
| ② | **Mine rules** | Turns rows into items (`column=value`, numeric columns binned once and frozen), mines frequent patterns on one half, keeps only rules that pass a significance test with multiple-comparison correction on the *other* half, then freezes each rule's target % on all `<N>` rows | Nothing in ReTabSyn knows about rules |
| ③ | **Sample** | Generates until it has the requested number of *parseable* rows, seeded, counting every failure, at either of two settings (§5) | ReTabSyn's sampler is unseeded, drops bad rows silently, and offers only its own temperature/top-k |
| ④ | **Score** | Per rule: the table's % versus the test split's %. Reduced to four numbers (§5), plus utility, privacy, fidelity | The paper's evaluation is rank-based, so a wrong-but-correctly-ranked percentage would not show up |

## 4. What we changed inside ReTabSyn: three small things

1. **Optional flags** — training seed, learning rate, batch size, checkpoint policy, pair-split seed,
   skip the final sample. With no flag given, the code behaves exactly as before. Needed because the
   original hard-codes seed 42 and leaves the learning rate at a library default.
2. **A crash guard** — when a column offers nothing to perturb to (a constant column, or a numeric
   column whose quantile bins collapse to one), leave that column alone for that pair instead of
   raising. Without it, ReTabSyn's pair builder cannot run at all on a dataset with a point-mass
   numeric column. Off by default; recorded as a deviation; every run logs how often it fired.
3. **A memory split** — the per-device batch is divided with accumulation steps, so the effective
   batch is the paper's. DPO keeps four forward passes per step and a shared GPU cannot hold the
   original batch for long rows.

Everything else the original does oddly is **kept, not fixed**. B has to be the real ReTabSyn
baseline; a repaired baseline would make the comparison meaningless.

## 5. The ideas you need, and nothing more

- **The floor** — the error the real training rows themselves make (§10). The yardstick: never compare against zero.
- **wMAE** — average gap between a rule's synthetic % and its true %, weighted by how much of the data
  the rule covers. One number per table.
- **Exaggeration** — the *direction* of the gap, signed so "+" always means "stronger than reality".
  Over-sharpening shows a consistent plus; washing out shows a consistent minus. Always read relative
  to the floor (§10).
- **Exception retention** — of the exceptions that genuinely exist, what share survives. 1.0 is right,
  0.2 means most were erased, 2.0 means they were invented. The guard against "fixing" calibration by
  turning soft rules into hard ones.
- **Two sampling settings** — *model* (temperature 1, no truncation) is what the model believes;
  *default* (the original's temperature 0.7 and top-k 50) is what it ships. Temperature alone turns a
  true 0.90 into 0.958, so the gates judge the model setting and report the default beside it —
  otherwise we would be studying a sampler knob.
- **Target versus held-out rules** — rules are split by consequent column: target rules may get
  training pairs, held-out rules never do. They are not unseen data; they answer "when we push the
  rules we aimed at, do the others move too?"
- **Why C uses soft labels** — DPO does not learn a probability; it shifts log-odds relative to a
  reference model. Feeding pairs in a 90/10 ratio counts the reference model's knowledge twice and
  multiplies it by 1/β, which turns a soft rule hard. C instead measures the gap between the model's
  current % and the target and encodes only that gap as one soft label, which lands on the target for
  any β.
- **The lever check (first step of Phase 2)** — for many rules another column almost settles the
  consequent, so the rule's % is really a *mix* of sub-populations, and editing the consequent column
  cannot move it. Phase 2 measures this first and stops to ask if most of the error lives in the mix.

## 6. Why there are so many files

Each group exists for one reason. None of it is method.

| What you see | Why it exists |
|---|---|
| `configs/ar/datasets/*.yaml` — one card per dataset | So the code contains no dataset name, column or value. Everything dataset-specific is in the card, and a test enforces that. This is what makes one codebase serve any dataset |
| `assoc/` — ~30 modules | The four stages above, the gates, Phase 2, and the shared run utilities. One module per job, not one per idea |
| `slurm/ar/` — job scripts + 2 pipeline commands | One command runs a whole phase in dependency order, and refuses to start if a precondition fails |
| `tests/` — 500+ tests | Mostly regressions that pin the reference dataset's exact counts, so any later change that breaks the pipeline fails loudly |
| `manifest.json` + `DONE` in every run folder | A run counts only with both, the expected row counts and a clean log. Partial runs are the easiest way to publish a wrong number |
| `docs/ar/*` | The protocol (what to run), status (what is proven, with paths), the decision log, the runbook |
| `reference/ar/` | Read-only provenance: the original sandbox scripts this code was ported from, used by equivalence tests |

## 7. The gates, in one line each

- **Gate 1** — does `<dataset>` have enough soft rules to study at `<N>` rows: at least 20 validated
  soft rules whose **confidence** (the target, measured on all `<N>` rows) sits in [0.6, 0.97], in
  every seed? Support plays no part here; it is only the 2% minimum that decides what gets counted
  at all. Below 0.6 a rule is weak, above 0.97 its
  exceptions cannot be told from noise, so the window is where exceptions exist and can be erased.
  It runs on the rules alone, before any GPU work, so a dataset that cannot answer the question is
  stopped and reported — never re-tuned.
- **Gate 2** — is B genuinely miscalibrated, in every seed, against the floor? "No problem" and "only
  the sampler" are valid verdicts; a null result is a result.
- **Go/no-go** — did C close enough of the gap, keep the exceptions, keep utility and privacy, and beat
  the cheap post-hoc fixes?
- **The prereg tag** — a git tag fixing the protocol, thresholds and rule sets before the first real
  run, so no threshold can be bent afterwards.
- **The sealed test split** — only the scorer reads it; rule selection, targets, tuning and pair
  building never do (§10).

## 8. Where the results appear

```
results/ar/<dataset>/     committed and small: rule sets, profiles, metric tables, figures
docs/ar/<dataset>/        gate2.md and phase2.md — the two verdicts you read
docs/ar/report.md         the final report
runs/                     git-ignored and large: models, 10,000-row tables, pools, job logs
```

## 9. Questions a reviewer will ask

- **"Isn't it circular to score against the test split when the rules came from the training rows?"**
  That is what the floor is for: the comparison is always against what the real training rows achieve
  on the test split, never against zero (§10).
- **"Why not train on the test split, so the model aims at the true percentage?"** Then it is no longer
  a test, and the method would need data a real user does not have (§10).
- **"Why not just filter or reweight the generated rows?"** That is baselines D2 and D3, and they are
  strong. C has to beat them on cost (rows generated per kept row, duplicates) or on held-out rules.
- **"Why soft-label DPO?"** Because 90/10 pairs overshoot to near-certainty, for the log-odds reason
  in §5.
- **"How do I know the thresholds were not moved?"** They are in the protocol and in a tag made before
  the first run, and every gate was tested through all its verdicts while no result existed.
- **"A dataset dropped out at Gate 1 — isn't that a weakness?"** It is a finding about where the method
  applies. Raising the training size after seeing a gate fail would make every later number adaptive.

## 10. Notes from reading, by phase

Answers to questions that came up while reading. One block per phase; it grows as we go.

### Phase 1 — prepare, mine, sample, score

**The split.** From 45,222 clean rows: **9,045 sealed** as the test split (same rows for every seed),
and from the remaining 36,177 a draw of **1,000 training rows** per seed, halved into 500 for finding
rules and 500 for confirming them. The other ~35,000 rows go unused — they exist so the three seeds
are three independent draws. The generator sees only the 1,000 rows (plus 5,000 SMOTE rows from them).

**Why only 1,000 of 36,000:** it is ReTabSyn's own small-data setting (SMOTE and DPO pairs are
small-data ideas); 36,000 rows would cost weeks of GPU for no extra insight; and soft rules only carry
honest uncertainty at this size.

**A rule has three percentages.** For "married people are male", at seed 0:

```
 0.80        0.85         0.90        0.95        1.00
   |-----------|-----|------|-----------|----------|
                  0.867    0.888                 1.00
            target (1,000   truth (9,045       "always male":
            rows) — what    sealed rows) —      exceptions erased
            training aims   what grading uses
            at
```

So we train towards 0.867 and are graded against 0.888. Landing near the target already costs ~0.021
on this rule, and **that miss is unavoidable** — nobody may look at 0.888.

**The floor is that unavoidable miss, measured.** Grade the 1,000 real rows themselves and they are
off by 0.030 across all rules (ACTUAL, seed 0). So the question is never "did you reach the truth?"
but "are you as close as the real rows are?" Measured so far: B lands at 0.098–0.146, i.e. 3–5× the
floor (ACTUAL, three seeds).

**Why not aim at the real percentage?** (1) Training on the rows you are graded on makes the exam an
answer key. (2) One leak kills the claim with any reviewer. (3) Mainly: a real user of synthetic data
*has* 1,000 rows and no hidden 9,045 — if they had them they would not need a generator. Aiming at
the truth would mean a method that only works when it is not needed.

**One subtlety.** The target is not just noisy, it is slightly *too strong*: rules got in because they
looked strong on the 1,000 rows. The real rows' own exaggeration is **+0.012** (ACTUAL, seed 0), so the
gates always read exaggeration as **model minus floor**, never raw.

**How a rule gets in.** The two halves have separate jobs: rules are *found* on the first 500,
then re-counted from scratch on the second 500 — a rule cannot fail on the rows it was picked for.
The never-married rule held at 50% then 51%, so it stayed; a fluke drops to the base rate and is
deleted. 457 proposals → 137 survivors. Only then is the percentage frozen, on all 1,000 rows.

**Why some weak-looking rules count.** Confidence is "how often it holds"; lift is "how much the
condition changed the odds". `{never-married} -> {age<26}` holds only 50.6% of the time, but under-26
is 19% overall, so the condition makes it 2.6x more likely. Both kinds matter, and the metrics weight
rules by how much of the data they cover.

**The borders.** Support 2%, confidence 50%, lift 1.2x, two-condition rules must beat their one-part
versions by 2 points, significance 0.05 (Holm-corrected across all candidates on the second half),
hard/soft at 98%, Gate 1 at >=20 rules with confidence in [0.6, 0.97]. They are conventional defaults,
not derived — what makes them sound is that they were frozen in `configs/ar/rules.yaml` and tagged
before any model ran, and apply identically to every method and every dataset.

**What is stored per seed** (`results/ar/<dataset>/rules/s{0,1,2}/`): `rules.json` (every rule with
its counts, percentage, uncertainty, hard/soft and group), `bins.json` (the frozen ruler),
`forbidden.json` (pairs that should essentially never occur), `summary.json` (the funnel and the
Gate 1 verdict).
