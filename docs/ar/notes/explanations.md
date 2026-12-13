# Explanations: the questions asked during the project, answered plainly

These are the explanations from the Oct 12 – Dec 3 Claude Code thread, grouped by topic instead of by date. They are meant for defending the work. Numbers are ACTUAL (real cluster runs) unless marked otherwise, and each one names the file it comes from. Numbers from the thread that could not be traced to a file were left out.

What happened, in order: [`history.md`](history.md). Every decision with its evidence: `docs/ar/status.md`.

---

## Part 1. The basics

### 1. What is the experiment really asking?

In real Adult data, 88.8% of married people are male; the other 11.2% are wives, who are real exceptions, not errors (REFERENCE, `docs/ar/research_spec.md`, line 14). Train a model on Adult rows, generate a fake table, and ask the same question:
- about 89%: the model kept the rule at its real strength;
- 100%: it erased the wives and turned a tendency into a law;
- 70%: it washed the pattern out.

**The question:** do synthetic tables keep each association at its real strength, exceptions included? If ReTabSyn's DPO stage distorts that, can a second DPO stage repair it?

### 2. A, B, C (and the D baselines)

| | What it is | Starts from | Training (protocol §1) |
|---|---|---|---|
| **A** | GReaT: GPT-2 trained to write rows as sentences (`age is 36, workclass is Private, ...`) | GPT-2 | 50 epochs, batch 64 (S32) |
| **B** | A plus ReTabSyn's DPO stage, as published | A | learning rate 1e-4, 3 epochs, batch 64 (S34); run as 16 × 4 |
| **C** | CaRTS calibration DPO, our stage | B | tuned on seed 0 (S74) |

- **D1–D3** were cheap competitors with no training: filter or resample B's rows afterwards. They answered "why RL?" on the first six datasets. They were dropped from later rounds at the user's request ("i do not want the D anywhere", Nov 28).
- **The comparison:** A shows what the plain generator does, B shows what ReTabSyn's DPO adds, and C shows how much of B's damage our stage repairs.

### 3. What is a seed?

One seed is one complete rerun with different random choices:
- which training rows are drawn;
- which rules come out of mining, and which become targets versus held out;
- the model's random initialisation and sampling.

The rule sets really differ between seeds. That is why three seeds are run: "it held on all three" is a real claim, while "it held on seed 0" could be luck.

### 4. What is the floor?

The model trains on only 1,000 rows (or 6,000), and the rule strengths measured on those rows are already slightly off the truth by chance. **The floor** is the error the real training rows themselves get when scored against the test split. It is the best a generator trained on them can reasonably reach. For example, Adult seed 0 has a floor of 0.0295 target-rule wMAE (`docs/ar/adult/gate2.md`, line 79). Without it, small-sample noise would be blamed on the model.

### 5. What are "model" and "default"?

Same trained model, two ways of sampling from it (S40):

| | Temperature | Top-k | Meaning |
|---|---|---|---|
| **model** | 1.0 | off | the model's own distribution: did the model learn the right strength? |
| **default** | 0.7 | 50 | the vanilla sampler: what a user actually gets |

A temperature below 1 sharpens the odds, so strong tendencies get stronger and exceptions vanish.
- **Illustration** (arithmetic, not a measurement): at temperature 0.7, a true 88.8% becomes about 95%.
- **Measured:** at the default setting, A kept only 0.545 of the real exceptions on Adult seed 0 (`docs/ar/adult/gate2.md`, line 94).

Both settings are reported: "model" is the audit, "default" is the reality check.

### 6. What are unreadable rows (parse failures)?

The model writes rows as sentences, and scoring turns them back into table rows. A mangled sentence can't be turned back, so it counts as a parse failure. The published ReTabSyn DPO made most of B's rows unreadable (item 10).

### 7. What are the gates, and why are they only notes now?

- **Gate 1:** does the dataset have at least 20 soft rules with a target confidence in [0.6, 0.97] (S29)? With fewer, there is too little to study.
- **Gate 2, part 1:** preconditions. Every table has 10,000 rows, the parse-failure rate is under 5%, and B's utility is not more than 0.01 below A's.
  - The 5% bar exists because of **survivorship bias**. If rows that break a rule are also more likely to be unreadable, discarding them makes the table look more rule-abiding than the model is. That would fake exactly the effect being measured.
- **Gate 2, part 2:** is B's distortion large enough to be worth fixing?
- **Since Oct 28, gates are notes, not deciders** (the user's decision; `status.md` §2.29). Every stage runs on every dataset, and each verdict is reported in one line beside the results.

### 8. Which rows are used for what?

From Adult's 45,222 clean rows (`docs/ar/OVERVIEW.md`, lines 166–167):

| Rows | How many | Used for |
|---|---|---|
| test split | 9,045 (same for every seed) | **scoring only**: the true confidences. Nothing that trains or tunes reads it |
| pool | 36,177 | 1,000 drawn per seed; the rest unused |
| training rows | 1,000 | the generator trains on these |
| …mining half | 500 | find candidate rules |
| …validation half | 500 | confirm them, so a rule must show up in data it was not found in |
| targets | all 1,000 | each rule's goal confidence for calibration and tuning |

**Why targets come from the 1,000 rows and not all rows:** the generator only ever sees those rows. Asking it to match rows it never saw would not be fair.

### 9. Which rules are studied, and the mentor's "confidence above 0.8" question

| Step | Setting |
|---|---|
| Find candidates on the mining half | confidence ≥ 0.5, lift ≥ 1.2, support ≥ 2%, up to 3 items in a rule (protocol §4.2, S22) |
| Confirm on the validation half | one-sided Fisher test with Holm correction, α = 0.05 (S23) |
| Hard or soft | target ≥ 0.98 means hard; everything else is soft (S25) |
| Gate 1 | at least 20 soft rules with a target in [0.6, 0.97] (S29) |

Weaker rules (0.5–0.8) are included on purpose. They have the most exceptions, which is where DPO's damage shows.

**The mentor's > 0.8 cut:** a split of the Adult results by confidence is in `status.md` §2.25 (line 1519). Below 0.8, tuned C-joint closed 55–58% of B's gap on every seed. Above 0.8 it swung: 99% / 46% / −54%. A 0.8 cut would drop most rules, including those where DPO does the most damage and C works best. **Recommendation given:** keep the range and report the > 0.8 split as an extra table.

---

## Part 2. What went wrong, and how C was made to work

### 10. The comma bug in published ReTabSyn

ReTabSyn's DPO code joins the two halves of each training pair without the `", "` between them. The model learns "no comma here", stops writing commas, and its sentences become unreadable. On Adult seed 0, 80% of B's rows could not be read (`status.md` §2.12).

The fix is an opt-in flag, `--join_with_separator`, which is off by default so vanilla is unchanged (§2.13). The broken B was kept as a finding (`B_quirk1`).

**The accurate statement:** published ReTabSyn DPO gives broken rows *and* damaged rules. Repaired by us, it gives good rows and *still* damaged rules.

### 11. Why the first C repaired nothing: "the mix"

Take the rule `Male → Husband`. Its confidence is "of all men, what fraction are husbands". Illustration (round numbers, not a measurement): real data has about 60 married men per 100 men, and B has about 68. Yet **B doesn't mislabel anyone**: every married man is still a husband. B's mistake is that **too many of its men are married.** That share inside the "if" group is what "the mix" means. The lever check measured this on Adult: the mix carries 25–46% of B's weighted rule gap across the three seeds, while labelling ("within") carries only 1.5–3.6% (`results/ar/adult/phase2/lever_check.md`, lines 18–20).

- **The first C's pairs:** "here is a row; fill in the blank: Husband or not?" This drills a step B already gets right. The real decision ("should this man be married at all?") happens earlier in the row, and C never trained it. All those pairs land on one shared model, so the side effects even pushed some values the wrong way.
- **Evidence that C did change the model, just not toward the targets:** two separately trained B models differ on 4.6% of target rules (noise), while C changed 23–38% of them (`status.md` §2.19, line 1308).
- **Five other explanations were tested and ruled out first** (§2.18): rules competing for the same values, rows missing from B's output, column order, rows cut short, and nonsensical pairs.

### 12. D3: why it worked on rules, and why it is not the answer

D3 has no training:
1. Weight each of B's 30,000 rows by raking (item 14).
2. Draw 10,000 rows in proportion to their weights.

It fixes the mix directly, because it decides how many rows of each kind end up in the table. Its costs (`status.md` §2.16–2.17, `docs/ar/results/results.md`):
- many duplicate rows;
- most of DPO's utility gain is lost;
- a large pool has to be generated every time new data is wanted.

### 13. C-joint, now method C: pairs of whole rows

D3 working was the clue. **D3 and C start from the same raking weights**, so C had the right correction available; its one-value pairs just could not carry the mix part of it. C-joint (`status.md` §2.19, §2.21–2.24) works like this:
- prompt `"age is 25,"`, the way every row starts;
- two **whole rows** from B's output;
- the row with the higher raking weight is preferred, with a soft label.

Because the two rows differ in every column, marital status included, training can change the mix. In theory the optimum of DPO training is the reference model reweighted by the reward. With the reward set to the raking weight, C aims at D3's corrected table, but writes it itself, with no duplicate rows. C-joint became method C in the codebase on Oct 28 (§2.24).

### 14. Raking: why it is needed and how it works

**Why:**
1. DPO needs to know which of two rows to prefer, but here no single row is wrong. A "married, wife, female" row is real; what's wrong is the proportion. Raking turns "this proportion is off" into a weight on every row:
   - **below 1:** B writes rows like this too often;
   - **above 1:** B writes them too rarely.
2. Rules overlap, so fixing one can disturb another. Raking fixes all target rules together, which gives each row one consistent weight.
3. It uses only B's own rows and the training-row targets. The test split is never touched.

**How:**
- For each rule, among the rows matching its "if" part, weight is shifted between rows with and without the "then" value until the weighted confidence equals the target.
- This cycles over all target rules, up to 200 rounds, until they match within 0.0001 (`configs/ar/rules.yaml`, `rake:`).
- Only target rules are used; held-out rules never are, which keeps them a fair test.
- **Limit:** raking can only reweight rows B actually wrote. A rule whose needed rows B never produced is "stuck"; on Adult only a few per seed were.

### 15. What a weight above 1 means for C

- Within a pair, the heavier row is preferred. The strength is the soft label σ(|log w₁ − log w₂|) (`docs/ar/protocol.md`, line 110). For example, weights 2 and 0.5 (ratio 4) give about 0.80.
- Nearly equal weights: the pair is skipped. Very large ratios are capped at |log ratio| = 3, about 20× (`configs/ar/phase2.yaml`, `lam_cap`).
- In the ideal case, C's probability of writing a row becomes B's probability times its weight:
  - weight 2: about twice as often;
  - weight 0.5: about half as often.
- With one epoch of training, C moves only part of the way, which is why it repairs part of B's damage rather than all of it.

**One line for a slide:** "Weight above 1 means B writes too few rows like this. In each pair the heavier row wins, so C learns to write more of them."

### 16. Learning-rate tuning, and why 1e-4 was dropped

C's settings come from a small grid on seed 0: learning rates 1e-6 / 1e-5 / 1e-4 × 1 or 3 epochs (S74). The winner has the lowest training-side rule error, as long as utility doesn't drop more than 0.01 below B's. The test split is never used.
- **Learning rate:** the step size of each weight update. Too small and the model barely moves; too large and it wrecks itself.
- **What happened at 1e-4:** C forgot how to write a row. **0 usable rows in 331,000 attempts** (`status.md`, line 1272).
- **What was done:** that setting was dropped and recorded as a deviation (decision log, Oct 26).

---

## Part 3. The v2 choices (after the professor's feedback)

### 17. SMOTE mostly repeats the real rows

ReTabSyn's recipe adds 5,000 SMOTE rows to the 1,000 real ones (S33). SMOTE makes each new row from a real row and a neighbour:
- **number columns:** a value in between;
- **category columns:** copied from the real row as is.

Measured: **61–67% of the 6,000-row training frame were exact copies of real rows** (`status.md`, line 1702; `docs/ar/datasets.md`, line 83). For rules about categories, SMOTE adds no new evidence.

### 18. What "the floor halves" means, and what it implies

With 6,000 real rows each rule rests on six times as many people, so its measured strength wobbles less. The target-rule floor went from 0.035 to 0.020 on Adult and from 0.047 to 0.022 on Bank (`docs/ar/results/results_v2_preface.md`, lines 10 and 62).

- **The damage is DPO's, not SMOTE's.** Relative to the floor, B's damage grows without SMOTE: 3.6× → 5× on Adult, 3.1× → 7.3× on Bank (same file, lines 19 and 72).
- **Which setting is which:**
  - **1,000 + SMOTE** stays the main setting: ReTabSyn as published, for small data.
  - **6,000 real rows** is the robustness check.

### 19. Picking 20 rules: leverage, closed itemsets, or greedy

- **Leverage:** ranks each rule on its own. The top 20 can be near-duplicates about the same few columns.
- **Closed itemsets:** "complete for the rule set" only on the sample mined. On a 500-row half, closure is mostly decided by chance, so the cut is random rather than meaningful.
- **Greedy (used):** picks one rule at a time:
  1. Take the rule B gets most wrong.
  2. Reweight B's rows on the rules picked so far.
  3. Rules fixed as a side effect drop out; take the worst remaining one.
  4. Repeat until there are 20.

  The 20 then cover different mistakes. It uses only training rows and B's samples (`status.md` §2.36–2.37).
- **On slides:** just "20 rules". If asked how they're picked: "one at a time, the rule the DPO model gets most wrong, after reweighting for the ones already picked."

### 20. Could the work stand without ReTabSyn? (idea, not run)

- **Tied to ReTabSyn:** the audit finding, and C as built, which starts from B.
- **Already general:**
  - the evaluation (is each rule's *strength* right, measured against the floor?) works for any tabular generator;
  - the method (rake the generator's own samples, build whole-row pairs, fine-tune with DPO) works for any language-model generator.
- **Experiments such a framing would need:**
  1. C starting from A instead of B;
  2. the audit on other generators (new packages, the user's call);
  3. more datasets.
- **Risks:**
  - related work on rule-based checks of synthetic data (Baowaly et al. 2019; Yang et al., ACL 2026, of which only the abstract was read);
  - resampling by the same weights already gets closer on target rules, so C's case is "a model, not a resampled table full of duplicates".

---

## Part 4. The paper-datasets round (Nov 24 – Dec 3)

### 21. Why 12 settings

- bean, churn, htru2, magic and shoppers run at both sizes (1,000 + SMOTE and 6,000 real rows).
- obesity and wilt run at 1,000 only. They have just 2,111 and 4,839 rows (`configs/ar/datasets/obesity.yaml`, line 3; `wilt.yaml`, line 34), so after the 20% test split they can't supply 6,000 training rows.
- 5 × 2 + 2 × 1 = 12 settings, × 3 seeds = 36 runs, each with A, B and C (C on all rules only).

### 22. What that round can and can't show

**Can show:**
- whether ReTabSyn's DPO damages the rules again;
- how much of B's gap C closes, per seed;
- whether the repair costs utility (AUROC);
- whether it carries over to held-out rules.

**Can't show:**
- whether C on 20 rules would do better: it was the stronger version on the first six datasets but was dropped for this round;
- "why RL?": there are no D baselines;
- much for bean, where B's rows are 96% unreadable (`docs/ar/results/results_paper_datasets.md`), so C has little to learn from.
