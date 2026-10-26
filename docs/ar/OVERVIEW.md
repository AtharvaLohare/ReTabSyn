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
                   │                            │
                   ▼                            │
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

## 3. How the data is split, and why

A dataset can be large — the reference one has 45,222 usable rows. We deliberately train on a small
slice of it:

```
45,222 clean rows
│
├── 9,045 rows (20%)  ─►  THE TEST SPLIT — sealed. Never trained on, never mined.
│                         The same rows for every seed. Used once, at grading time.
│
└── 36,177 rows (80%) ─►  the "pool"
      │
      ├── 1,000 rows  ─►  THE TRAINING ROWS for one seed
      │     │             (seeds 0, 1, 2 draw three different thousands)
      │     ├── 500 ─► mining half:     rules are discovered here
      │     └── 500 ─► validation half: rules must survive a significance test here
      │
      └── ~35,000 rows ─► deliberately unused
```

The generator sees **only** those 1,000 rows (plus the 5,000 SMOTE rows derived from them).

**Why only 1,000 rows, when 36,000 are available?**

1. That is ReTabSyn's own setting: its SMOTE augmentation and its DPO pairs are small-data ideas.
   With 36,000 real rows you would not reach for either.
2. Cost: A is 50 epochs of GPT-2, B is DPO on top, times three seeds — about half an hour per model
   at 1,000 rows, and weeks at 36,000 on one shared GPU, for no extra insight.
3. Soft rules only exist with honest noise at this size. A rule's percentage measured on 1,000 rows
   carries real uncertainty, which is exactly what the study is about.

The ~35,000 unused rows are what make three *independent* draws possible, so every finding has to
replicate three times — while the test split stays identical, so the truth never moves between seeds.

**Why split the 1,000 again, 500/500?** Small samples throw up coincidences. A rule found on one half
must pass a significance test on the *other* half before it is allowed into the study. Only then is
its percentage frozen, using all 1,000 rows.

| Rows | Its one job |
|---|---|
| 500 (mining) | propose candidate rules |
| 500 (validation) | confirm they are not coincidences |
| 1,000 (both halves) | freeze each rule's **target %** — the number training may aim at |
| 9,045 (test) | the **truth** the scorer grades against, and the floor |

## 4. The three percentages of one rule — the part worth reading twice

Take the rule "married people are male". Three different percentages exist for it, and keeping them
apart is the whole design:

```
  0.80        0.85         0.90        0.95        1.00
    |-----------|-----|------|-----------|----------|
                   0.867    0.888                 1.00
                     ▲        ▲                     ▲
                     |        |                     |
              what we are   THE REAL             "always male":
              allowed to    ANSWER                exceptions
              see           (sealed until          erased
              (1,000 rows)   grading)
```

| Percentage | Measured on | Example | Who may use it |
|---|---|---|---|
| **target** | the 1,000 training rows | 0.867 | training — this is what our new stage C aims at |
| **synthetic** | the generated table | measured per run | the scorer |
| **truth** | the 9,045 sealed rows | 0.888 | the scorer only, at grading time |

So we train towards 0.867 and are graded against 0.888. The model will land near 0.867, which is
about 0.021 off. **That miss is unavoidable**, because nobody is allowed to see 0.888.

**That unavoidable miss is the floor.** We measure it by grading the 1,000 real rows themselves: over
all rules they are off by 0.030 on average (ACTUAL, seed 0). Real data, graded fairly, scores 0.030 —
not 0. So the question is never "did you reach the truth?" but:

> **"Are you as close as the real rows are?"**

| Who | Where its tables land | Distance from the truth | Reading |
|---|---|---|---|
| the 1,000 real rows | ≈ the target | **0.030** (the floor) | the best anyone can do |
| **B** = ReTabSyn's DPO | pushed up toward 1.00 | **0.098 – 0.146** | 3–5× worse than the floor (ACTUAL, 3 seeds) |
| **C** = our new stage | should come back near the target | aiming at ≈ 0.030 | what Phase 2 tests |

**"Why not just aim at the real answer?"** Three reasons, the third being the real one:

1. It would stop being a test. Training on the rows you are graded on turns the exam into an answer
   key: the score rises and the information drops to zero.
2. Nobody would believe the result. The first reviewer question is "did the test data leak into your
   method?", and one yes kills the claim. Hence only the scorer may open that file, enforced by a test.
3. **The 1,000 rows are not a handicap we invented — they are the real situation.** You want synthetic
   data precisely because real rows are scarce or private. If a user had 9,045 extra real rows, they
   would use those and need no generator at all. Aiming at the truth would mean building a method that
   only works when it is not needed.

One more subtlety, because it explains a design decision: the target is not merely noisy, it is
slightly **too strong** on average. Rules entered the study *because* they looked strong on the 1,000
rows, so selection favours rules whose target overshoots reality. The floor shows it: the real rows'
own exaggeration is **+0.012**, not 0 (ACTUAL, seed 0). A model that hit every target perfectly would
inherit that. So the gates always measure exaggeration as **model minus floor**, never raw.

## 5. The four added stages

| # | Stage | What it does | Why it is not ReTabSyn's own code |
|---|---|---|---|
| ① | **Prepare** | §3: seals a test split, draws `<N>` training rows per seed, halves them | ReTabSyn has no sealed test split and no mining/validation halves |
| ② | **Mine rules** | Turns rows into items (`column=value`, numeric columns binned once and frozen), mines frequent patterns on one half, keeps only rules that pass a significance test with multiple-comparison correction on the *other* half, then freezes each rule's target % on all `<N>` rows | Nothing in ReTabSyn knows about rules |
| ③ | **Sample** | Generates until it has the requested number of *parseable* rows, seeded, counting every failure, at either of two settings (§6) | ReTabSyn's sampler is unseeded, drops bad rows silently, and offers only its own temperature/top-k |
| ④ | **Score** | Per rule: the table's % versus the test split's %. Reduced to four numbers (§6), plus utility, privacy, fidelity | The paper's evaluation is rank-based, so a wrong-but-correctly-ranked percentage would not show up |

## 6. What we changed inside ReTabSyn: three small things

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

## 7. The ideas you need, and nothing more

- **The floor** — §4. The yardstick. Never compare against zero.
- **wMAE** — average gap between a rule's synthetic % and its true %, weighted by how much of the data
  the rule covers. One number per table.
- **Exaggeration** — the *direction* of the gap, signed so "+" always means "stronger than reality".
  Over-sharpening shows a consistent plus; washing out shows a consistent minus. Always read relative
  to the floor (§4).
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

## 8. Why there are so many files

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

## 9. The gates, in one line each

- **Gate 1** — does `<dataset>` have enough soft rules to study at `<N>` rows? If not, it is stopped and
  reported, not re-tuned.
- **Gate 2** — is B genuinely miscalibrated, in every seed, against the floor? "No problem" and "only
  the sampler" are valid verdicts; a null result is a result.
- **Go/no-go** — did C close enough of the gap, keep the exceptions, keep utility and privacy, and beat
  the cheap post-hoc fixes?
- **The prereg tag** — a git tag fixing the protocol, thresholds and rule sets before the first real
  run, so no threshold can be bent afterwards.
- **The sealed test split** — only the scorer reads it; rule selection, targets, tuning and pair
  building never do (§4).

## 10. Where the results appear

```
results/ar/<dataset>/     committed and small: rule sets, profiles, metric tables, figures
docs/ar/<dataset>/        gate2.md and phase2.md — the two verdicts you read
docs/ar/report.md         the final report
runs/                     git-ignored and large: models, 10,000-row tables, pools, job logs
```

## 11. Questions a reviewer will ask

- **"Isn't it circular to score against the test split when the rules came from the training rows?"**
  That is what the floor is for: the comparison is always against what the real training rows achieve
  on the test split, never against zero (§4).
- **"Why not train on the test split, so the model aims at the true percentage?"** Then it is no longer
  a test, and the method would need data a real user does not have (§4).
- **"Why not just filter or reweight the generated rows?"** That is baselines D2 and D3, and they are
  strong. C has to beat them on cost (rows generated per kept row, duplicates) or on held-out rules.
- **"Why soft-label DPO?"** Because 90/10 pairs overshoot to near-certainty, for the log-odds reason
  in §7.
- **"How do I know the thresholds were not moved?"** They are in the protocol and in a tag made before
  the first run, and every gate was tested through all its verdicts while no result existed.
- **"A dataset dropped out at Gate 1 — isn't that a weakness?"** It is a finding about where the method
  applies. Raising the training size after seeing a gate fail would make every later number adaptive.
