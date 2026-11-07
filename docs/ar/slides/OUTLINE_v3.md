# Deck 3 outline: project presentation to the professor

**Status:** BUILT on 2026-11-07, after the user's approval:
- generator `slides_gen/page4.py`, data `deck/data_v3.json` (from `slides_gen/collect_v3.py`);
- deck `deck/retabsyn_project.html`, published privately at https://claude.ai/artifact/Gdhk19JyuUpeZ7iG2nyQbG.

**Refined on 2026-11-07, at the user's request:**
- the type is larger throughout;
- the opening now runs from the general setting, to the available work (3.1 from GANs to RL fine-tuning, 3.2 why RL,
  3.3 ReTabSyn as the latest step), to the audit (4);
- the slide “Why we picked ReTabSyn up” is gone, and its point (A and B share one base model) is the bridge into the audit;
- the title and running header no longer name ReTabSyn.

The deck, not this outline, is the source of the final wording. The build changed six things:
1. Mushroom's Stage C finished during the build. It passed the four checks, and it is the one setting where
   Stage C does not repair (−6%). 8.6 explains why from its raking facts (`runs/mushroom/phase2/s*/C*/pair_stats.json`).
2. Hardening counts the soft rules whose test-split confidence is 0.70–0.97, as `assoc/metrics.py` does.
3. D3's “repeated draws” is its own index-based measure. C writes fresh rows, so there is no like-for-like
   number for C, and none was computed.
4. Only two step-through figures remain (5.1 and 8.1). Open the deck with `#static` to show every figure
   in its final state, for converting it to slides.
5. 7.4–7.6 split the long formulas over two lines.
6. 8.10 leaves out exaggeration, to keep the table readable; B.2 keeps every per-seed share.

**What it is:** a compilation of the whole project for the professor. It is not a conference talk, and
paper writing comes later.

**Style:** `docs/ar/slides/STYLE.md`. Same generator family as decks 1 and 2: `page4.py` → `deck/retabsyn_project.html`.

## Conventions

- **Every number is ACTUAL:** a mean of seeds 0/1/2, model setting, read from
  `runs/<d>/phase1/scores/<label>_s{0,1,2}/summary.json`, unless another source is named.
- **Gap closed** = (B − X) / (B − floor), per seed on target-rule wMAE, then averaged.
- **Names:**
  - A = GReaT;
  - B = ReTabSyn (GReaT + DPO);
  - C = our Stage C on all target rules;
  - **"C, 20 rules"** = Stage C on 20 of them. This is the headline. Never say "greedy", and don't explain
    how the 20 are chosen.
- **Colours:** A grey, B orange, C light blue, "C, 20 rules" blue, the real training rows a black line.
- **Wording:**
  - "confidence" and "support" first appear in section 7; before that, say "holds in 89% of rows" or
    "rule strength";
  - no FD work;
  - gate verdicts get one line at most.
- **Mushroom:** fully scored (jobs 44716–44737). C and C, 20 rules do not repair it; see 8.6.

## Structure

| Professor's order | User's heading | Sections | Pages |
|---|---|---|---|
| Motivation | overall scenario | 0 Title, 1 Work done, 2 The setting | 4 |
| Motivation | how we picked ReTabSyn up | 3 ReTabSyn | 3 |
| Motivation | shortcomings and data | 4 How we ran it, 5 What ReTabSyn's RL does to the rules | 7 |
| Architecture | solution architecture | 6 Our pipeline | 3 |
| Explanation | methodology | 7 Method: rules, metrics, sources, DPO, raking, pairs and loss, Stage C settings, what we tried | 8 |
| Results | improvements | 8 Results, 9 What we can claim, 10 Next steps | 15 |
| | | Backup: Q&A, number tables | 2 |

That comes to about 42 pages. Every slide has a running header, a numbered title, one lead sentence that
states the finding, and then the figure or table.

---

## Part I: Motivation

### 0 · Title
- **Title:** "Keeping a table's rules in ReTabSyn: audit and calibration".
- **Kicker:** "Project presentation".
- **Byline:** Atharva Lohare · November 2026.
- **Component:** `.titlepage` (`page3.py:206`).

### 1 · Work done
- **Lead:** "We added rule mining to ReTabSyn, measured what its RL stage does to a table's rules, built a
  stage that repairs them, and ran it on six datasets."
- **Component:** `ol.timeline` (`page3.py:214`). Each item links to its section.

| when | item |
|---|---|
| Oct 11–12 | Rule mining built into the pipeline |
| Oct 25–26 | Audit of ReTabSyn on Adult, 3 seeds |
| Oct 26–28 | Stage C; the version that works uses pairs of whole rows |
| Oct 28 | Bank Marketing |
| Oct 30 → Nov 5 | Your suggestions: 6,000 real rows, and fewer rules ("C, 20 rules") |
| Nov 6–7 | Four more datasets: Hotel, ACS Income, Census-KDD, Mushroom |

Dates come from `docs/ar/status.md` §2.7–2.40.

### 2 · The setting

**2.1 Fully synthetic tables**
- **Lead:** "A generator learns a table and writes a new one, row by row, that can be shared in place of
  the real one."
- **Left panel, why:** sharing without exposing people, privacy, more rows for training.
- **Right panel, existing work by family:**
  - GANs and VAEs: CTGAN and TVAE (Xu et al., NeurIPS 2019);
  - diffusion: TabDDPM (Kotelnikov et al., ICML 2023);
  - language models: GReaT (Borisov et al., ICLR 2023), then ReTabSyn (arXiv 2603.10823).
- **Note:** "Relational" here means relationships between the columns of one table, not links across
  tables.
- **Component:** `.numgrid2` with two `.npanel`s.

**2.2 The problem: M rules a user cares about**
- **Lead:** "A real table carries regularities. A user names M of them, and a good synthetic table keeps
  each one as strong as it really is."
- **Example (Adult, seed 0, `deck/data.json` examples):**
  - "married → male": real data 88.8%, the training rows 86.7%;
  - the bar shows a real split of 89 / 11;
  - two wrong tables beside it: "100% (exceptions erased)" and "60% (rule erased)".
- **Statement:** the table must keep the strength of each of the M rules, not only predict the label.
- **Component:** the `.rbar` bars from `page2.RAKE_HTML`, without the raking text.

### 3 · ReTabSyn

**3.1 How ReTabSyn works**
- **Lead:** "ReTabSyn fine-tunes GReaT with DPO, using pairs built around the class label, and is judged by
  a classifier's AUROC."
- **Figure:** ReTabSyn's part of the pipeline (`gen3.pipeline()`, first layer only):
  - training rows → A: GReaT (GPT-2 fine-tuned on rows written as text);
  - → B: DPO with Type I pairs (label replaced) and Type II pairs (one column of a correlated pair
    perturbed);
  - → synthetic table.
- **Caption:** utility = mean AUROC of six classifiers trained on the synthetic table and tested on the
  real test split.

**3.2 Why we picked ReTabSyn up**
- **Lead:** "It is the newest LLM generator with an RL stage, and its two models let us measure exactly
  what the RL stage changes."
- **Left `.npanel`, what it offers:**
  - recent (arXiv 2603.10823);
  - open code;
  - A and B share one base model and the same training rows, so any difference is the RL stage.
- **Right `.npanel`, what it does not check:**
  - its pairs touch only the label, or one column of a correlated pair;
  - its results report utility only;
  - nothing measures whether the rest of the table keeps its regularities.

**3.3 Why RL**
- **Lead:** "DPO is reinforcement learning without a separate reward model, and preferences are a natural
  way to state a property of a whole table."
- **Three `.npanel`s:**
  1. **DPO is RL.** It optimises "reward − β·distance from the starting model", the RLHF objective
     (Ouyang et al., NeurIPS 2022), solved directly from preference pairs (Rafailov et al., NeurIPS 2023).
  2. **Tables need preferences.** "89% of married people are male" holds for a table, not for a row. No
     single row is right, but of two rows we can say which one moves the table toward 89%.
  3. **Same tool, new target.** ReTabSyn uses RL for the label; we use it for the user's M rules.
     The maths is in 7.4 and 7.6: the RL optimum is exactly the corrected table.

---

### 4 · How we ran it

**4.1 Setup**
- **Lead:** "ReTabSyn's own code, three seeds, a sealed test split, and the real training rows as the
  yardstick."
- **Figure:** `gen3.split_fig()`, Adult: pool 36,177 rows, test split 9,045 rows, 1,000 training rows.
- **Bullets:**
  - vanilla ReTabSyn (`main@59f4898`), with its known quirks kept;
  - one added flag fixes a separator bug. Without it, 80% of B's rows on Adult seed 0 could not be read
    (0.80 → 0.07, `status.md` §2.12–2.13);
  - every model writes 10,000-row tables;
  - the test split is read only by the scorer;
  - **floor** = the real training rows scored against the test split: the best a table built from those
    rows can expect.

**4.2 The data: 6 datasets, 8 settings**
- **Lead:** "Six public datasets from four domains (census, banking, hotels, biology), run in ReTabSyn's
  setting, plus Adult and Bank with 6,000 real rows."
- **Component:** booktabs table. Sources: `configs/ar/datasets/<d>.yaml` (`expected`, columns minus
  `drop_columns`), and `target_n_rules` from B's summaries.

| dataset | domain | rows | columns | test rows | target rules per seed |
|---|---|---|---|---|---|
| Adult | census income | 45,222 | 15 | 9,045 | 66 / 88 / 97 |
| Bank Marketing | bank calls | 45,211 | 16 | 9,043 | 88 / 77 / 85 |
| Hotel Booking | hotel bookings | 119,386 | 20 | 23,878 | 165 / 193 / 144 |
| ACS Income | US census 2018 | 1,664,500 | 9 | 332,900 | 34 / 20 / 21 |
| Census-KDD | US census | 215,574 | 14 | 43,115 | 163 / 167 / 288 |
| Mushroom | biology | 8,124 | 22 | 1,625 | 910 / 853 / 983 |
| Adult, 6,000 real | | | | 9,045 | 148 / 87 / 224 |
| Bank, 6,000 real | | | | 9,043 | 285 / 240 / 257 |

- **Footnote:** ReTabSyn's setting is 1,000 real rows + 5,000 SMOTE rows. The 6,000-real-row runs follow
  your suggestion of 10-30.

### 5 · What ReTabSyn's RL does to the rules

**5.1 Four measures on all 8 settings**
- **Lead:** "On every setting, B misses the rules by 3–7× more than the real rows do; A, without RL,
  stays close."
- **Component:** four-measure step-through (`page3.panel()` / `FIG_DMG`), extended from 2 to 8 rows. Steps:
  Utility → Rule error → Hardening → Exceptions.
- **Plain-word definitions on this slide** (formulas wait for 7.2):
  - rule error = how far each rule's strength is from the real data, on average;
  - hardening = rules that really hold in under 98% of rows but are written as near-always (99% or more);
  - exceptions kept = how many of the real exceptions survive.

| setting | rule error: floor / A / B | B ÷ floor | hardening A → B | AUROC A → B |
|---|---|---|---|---|
| Adult | 0.035 / 0.043 / 0.127 | 3.7× | 0% → 16% | 0.802 → 0.826 |
| Bank | 0.047 / 0.046 / 0.144 | 3.1× | 0% → 27% | 0.664 → 0.681 |
| Hotel | 0.030 / 0.033 / 0.134 | 4.5× | 0% → 36% | 0.776 → 0.756 |
| ACS Income | 0.033 / 0.050 / 0.117 | 3.6× | 0% → 12% | 0.764 → 0.759 |
| Census-KDD | 0.035 / 0.049 / 0.111 | 3.2× | 0.4% → 24% | 0.760 → 0.764 |
| Mushroom | 0.034 / 0.049 / 0.213 | 6.3× | 0.1% → 25% | 0.982 → 0.975 |
| Adult, 6k | 0.020 / 0.049 / 0.105 | 5.1× | 0% → 22% | 0.810 → 0.840 |
| Bank, 6k | 0.022 / 0.033 / 0.160 | 7.2× | 0% → 49% | 0.670 → 0.668 |

Exception retention per setting is read at build time (`target_exception_retention`).

**5.2 The damage, rule by rule**
- **Lead:** "Three Adult rules: DPO weakens one and over-strengthens two."
- **Component:** deck 1's rule-dot figure (`page.rule_dots_anim()`).
- **Data (seed 0, `deck/data.json`), real test / A / B:**
  - married → male: 0.888 / 0.893 / 0.698;
  - divorced → female: 0.598 / 0.592 / 0.913;
  - under 26 and never married → own child: 0.603 / 0.675 / 0.865.

**5.3 What the damage buys**
- **Lead:** "The utility gain that would justify the damage appears in only 3 of 8 settings."
- **Gains:** B beats A by more than 0.01 AUROC on Adult (+0.024), Bank (+0.017) and Adult 6k (+0.030).
- **Elsewhere:** between −0.007 and +0.004, and Hotel −0.020.
- **Component:** the utility step of 5.1 as a dumbbell figure, plus a `.remark`: "Our protocol (10,000 rows,
  six classifiers). ReTabSyn's own datasets and settings differ, so this is not a re-test of its reported
  numbers."

**5.4 More real data does not fix it**
- **Lead:** "With 6,000 real rows instead of 1,000 + SMOTE, the floor halves but B does not follow it."
- **B ÷ floor:** Adult 3.7× → 5.1×, Bank 3.1× → 7.2×.
- **Hardening:** 16% → 22% and 27% → 49%.
- **Component:** a small two-panel dumbbell, or a booktabs table.

**5.5 Why it happens**
- **Lead:** "ReTabSyn's pairs teach 'right label over wrong label'. No pair asks the model to keep the 11%
  of rows that are exceptions."
- **Component:** `.conclude` with three bullets:
  1. the pairs target the label;
  2. DPO pushes probability toward the preferred rows, so the most common pattern grows;
  3. AUROC only ranks, so it cannot see this.
- Then a button to section 6.

---

## Part II: Architecture

### 6 · Our pipeline

**6.1 The pipeline and our additions**
- **Lead:** "ReTabSyn runs unchanged. We add rule mining, an audit against the test split, and Stage C
  after B."
- **Component:** box diagram in the `changed_svg()` style:
  - training rows → rule mining (the M rules and their targets) → A · GReaT → B · ReTabSyn DPO;
  - → C and "C, 20 rules" → audit (every rule scored on the test split);
  - legend: new / unchanged.

**6.2 Stage C in four steps**
- **Lead:** "Stage C keeps training B with DPO, using only the training rows, the rule targets, and B's
  own samples."
- **Component:** `gen3.stagec()`:
  1. B writes 30,000 rows;
  2. weight every row so the weighted rows match the M rules;
  3. build 12,000 pairs of whole rows, preferring the heavier one;
  4. DPO from B, with B frozen as the reference.
- No formulas here; the maths for steps 2–4 is in 7.5–7.6, with a button linking to it.

**6.3 "C, 20 rules"**
- **Lead:** "When a dataset has hundreds of rules, Stage C trains on 20 of them, and the others still
  improve."
- **Component:** `.callout` with M per setting next to 20, for example Hotel 144–193 → 20 and Census-KDD
  163–288 → 20.
- **Footnote:** "Also tried: the 20 rules with the highest leverage; they did less well (deck 2)."

---

## Part III: Explanation (support and confidence start here)

### 7 · Method

**7.1 Association rules**
- **Lead:** "Rules come from the training rows of each seed: found on one half, confirmed on the other."
- **Definitions:**
  - support(A) = share of rows containing A;
  - confidence(A → b) = support(A ∪ b) / support(A);
  - soft rule: confidence below 0.98;
  - target rules: the ones Stage C trains on;
  - held-out rules: never shown to Stage C.
- **Component:** `gen3.split_fig()` (mining half 500 / validation half 500) + `parts.json["proc"]`.

**7.2 What we measure**
- **Lead:** "Each rule's confidence in a synthetic table is compared with the real test split."
- **Component:** `parts.json["notation"]` + `["defs"]`, with `gen3.formula()` for wMAE, exaggeration,
  hardening rate and exception retention, plus one more box:
  - share of B's gap closed = (B − X)/(B − floor);
  - utility (AUROC);
  - malformed rows (parse-failure rate).

**7.3 Where the metrics come from**
- **Component:** deck 2's sources table (`page3.py:229`), reused verbatim.

#### The maths, kept to three slides (7.4–7.6), then the settings (7.7)

Each math slide has at most four formulas, each with a one-line plain reading beside it. The formulas
use `mtext` / `frac` from `gen3.py`, in a `.npanel` per formula.

**Notation**, shown once at the top of 7.4 and reused after:
- a pair from one prompt: y⁺ is the chosen row, y⁻ the rejected one;
- π is the model being trained; π_ref is the frozen reference;
- σ is the logistic function; β is the DPO temperature;
- rule k is A_k → b_k, with target t_k (its confidence on the training rows);
- w_i is the weight of B's pool row i.

**7.4 The losses: GReaT, DPO, and ReTabSyn**
- **Lead:** "GReaT learns rows with the ordinary language-model log loss. DPO then solves the RL fine-tuning
  objective in closed form, so it trains on preference pairs with no reward model, and ReTabSyn adds one
  penalty term."

| # | formula | plain reading |
|---|---|---|
| 1 | L_A = −Σ_t log π(s_t \| s_<t), where s = "col is value, col is value, …" in a random column order | GReaT (A): next-token log loss (cross-entropy) on rows written as text (Borisov et al., ICLR 2023) |
| 2 | max_π E_{x∼π}[R(x)] − β·KL(π ‖ π_ref)  ⇒  π*(x) = π_ref(x) · exp(R(x)/β) / Z | RL fine-tuning: earn reward and stay close to the starting model. Its best answer is the start, tilted by the reward |
| 3 | m = [log π(y⁺) − log π_ref(y⁺)] − [log π(y⁻) − log π_ref(y⁻)];  L_DPO = −log σ(β·m) | DPO: a log loss saying "y⁺ beats y⁻", measured relative to the reference (Rafailov et al., NeurIPS 2023) |
| 4 | L_B = −log σ(β·m) + λ·max(0, log π_ref(y⁺) − log π(y⁺)), with β = 0.1, λ = 0.1, π_ref = A | ReTabSyn (DPO-Positive): also never let the chosen row's probability fall below the reference's. Its pairs are Type I (label replaced) and Type II (correlated column perturbed) |

Sources: `docs/ar/research_spec.md` §2.1; vanilla defaults `DPOFeatureAndTarget.py:650-652`.

**7.5 Calibration step 1: raking B's rows to the M rules**
- **Lead:** "Each of B's 30,000 rows gets a weight so that, counting weighted rows, every target rule holds
  exactly as often as in the training rows."

| # | formula | plain reading |
|---|---|---|
| 1 | ĉ_k(w) = Σ_{i ∈ A_k, b_k} w_i / Σ_{i ∈ A_k} w_i | the rule's confidence in B's weighted rows |
| 2 | w_i ← w_i · t_k / ĉ_k if row i has b_k;  w_i ← w_i · (1 − t_k)/(1 − ĉ_k) if not (rows in the region only) | scale the two sides of the rule until it hits its target; the region's total weight is unchanged |
| 3 | repeat over all k, up to 200 sweeps, until max_k \|ĉ_k − t_k\| < 10⁻⁴ | iterative proportional fitting (Deming and Stephan, 1940) |

- **Right half:** the married → male bars from `page2.RAKE_HTML` (Adult seed 0: B 0.698 → target 0.867;
  married men get weights above 1, married women below 1).
- **Footnote:** a rule whose region has no rows with b_k, or none without it, is "stuck". Raking cannot
  create rows B never wrote.
- **Source:** `assoc/baselines.py:36-71` (`rake`).

**7.6 Calibration step 2: pairs, the loss, and where it lands**
- **Lead:** "Pairs of B's own rows, preferring the heavier one by exactly its weight, make DPO's best answer
  B re-weighted to the rules."

| # | formula | plain reading |
|---|---|---|
| 1 | two pool rows i, j with the same first value (the sampler's prompt, for example "age is 37,"); y⁺ = the heavier row | pairs of whole rows that start the same way |
| 2 | q = σ(β · min(\|log w_i − log w_j\|, 3)) | soft label: how strongly y⁺ is preferred |
| 3 | L_C = −q·log σ(β·m) − (1 − q)·log σ(−β·m) + λ·max(0, log π_ref(y⁺) − log π(y⁺)), with π_ref = B, β = 1, λ = 0.1 | a log loss (binary cross-entropy) between the soft label q and the model's preference σ(β·m), plus ReTabSyn's penalty. With q = 1 it is exactly L_B |
| 4 | at the minimum, β·m = logit q, so log [π(y⁺)/π(y⁻)] − log [π_B(y⁺)/π_B(y⁻)] = log w⁺ − log w⁻, which gives π_C(x) ∝ π_B(x) · w(x) | C writes B's rows in proportion to their weights: the corrected table. This is formula 2 of 7.4 with R = log w and β = 1 |

- **`.remark`:** "Exact for β = 1, for pairs below the cap of 3, and while the DPO-Positive term is
  inactive; C must also generalise from 12,000 pairs to every row." (`status.md` §2.19; `assoc/calibrate.py`
  `build_joint_pairs`, `soft_dpo_positive_loss`.)
- **Bottom line, linking back to 3.3:** "This is why we use RL here: the RL optimum is the table we want."

**7.7 Stage C, every setting on one page**
- **Lead:** "One set of Stage C settings for every dataset, chosen once on Adult."
- **Component:** booktabs table. Sources: `configs/ar/phase2.yaml` and
  `results/ar/{adult,bank}/phase2/tuning_selection.json`.

| step | setting |
|---|---|
| Pool | 30,000 rows from B, model setting (temperature 1.0) |
| Rules | all target rules (C), or 20 of them ("C, 20 rules"); scoring always uses every rule |
| Raking | up to 200 sweeps, stop at 10⁻⁴; stuck rules skipped |
| Pairs | 12,000 per seed; rows share the first value; skip \|log w_i − log w_j\| < 0.05; cap 3 |
| Loss | soft-label DPO + DPO-Positive term; β = 1, λ = 0.1; reference = frozen B |
| Training | learning rate 3×10⁻⁵, 1 epoch, batch 16 |
| How that was chosen | grid of learning rate {1×10⁻⁵, 3×10⁻⁵} × epochs {1, 3} on Adult seed 0; lowest rule error with utility within 0.01 of B. Bank's own grid chose the same point; the other datasets reuse Adult's |
| Output | a 10,000-row table from C, scored exactly like A and B |

**7.8 What we tried before this design**
- **Lead:** "Three earlier designs failed and were dropped. The whole-row version is the one that works."
- **Component:** booktabs table:

| tried | what happened | evidence |
|---|---|---|
| Pairs that change only the rule's right-hand value ("given this row, prefer X over Y") | no repair on Adult (wMAE 0.144–0.158 against B's 0.146), because such pairs cannot change how many rows of each kind are written | ACTUAL, `status.md` §2.18–2.19 |
| Pairs of whole rows weighted by raking (now Stage C) | works | ACTUAL, §2.19–2.24 |
| Pairs at the rule's frequency (90/10) | overshoots to 0.95–1.00 | TOY, §3 |
| Hard filtering of rows | no help on soft rules (0.079 → 0.081) | STAND-IN, §3 |

---

## Part IV: Results and improvements

### 8 · Results

**8.1–8.8 One page per setting**
- **Component:** `results4()` + `walkfig()` + `res_notes()`. Steps: Floor and A → + B → + C → + C, 20
  rules. Target and held-out panels, per seed and mean.
- **Lead pattern:** "<Dataset>: "C, 20 rules" repairs X% of B's damage on target rules (C: Y%)."
- **Mushroom:** full results; an orange remark gives the raking facts that set it apart.

| page | setting | "C, 20 rules": target (per seed) | C: target | "C, 20 rules": held-out | C: held-out |
|---|---|---|---|---|---|
| 8.1 | Adult | 59% (72 / 45 / 60) | 52% | 44% | 39% |
| 8.2 | Bank | 52% (40 / 80 / 37) | 55% | −1% | 6% |
| 8.3 | Hotel | 46% (37 / 54 / 46) | 29% | 7% | −6% |
| 8.4 | ACS Income | 74% (56 / 74 / 92) | 71% | 19% | 21% |
| 8.5 | Census-KDD | 59% (63 / 54 / 58) | 38% | 21% | 24% |
| 8.6 | Mushroom | −6% (−2 / 18 / −33) | −3% | −18% | −20% |
| 8.7 | Adult, 6k | 53% (50 / 63 / 46) | 33% | 30% | 27% |
| 8.8 | Bank, 6k | 25% (27 / 25 / 22) | 16% | 10% | −7% |

Census-KDD passed the four checks on 2026-11-07: DONE, manifest, 10,000 rows in all 12 C tables, and logs
holding only the usual conda entry-point warning. It still needs a `status.md` entry.

**8.9 All settings side by side**
- **Lead:** "'C, 20 rules' repairs 25–74% of B's damage on target rules, and more than plain C in 6 of 7
  settings."
- **Component:** `all4_svg()` extended: one pair of bars per setting (C, "C, 20 rules") with seed dots.
  Below it, the target and held-out table.
- **Means across the 7 settings:** "C, 20 rules" 53%, C 42%. Recomputed at build time from unrounded
  values.

**8.10 Side effects**
- **Lead:** "The repair keeps utility and reduces malformed rows."
- **Component:** `side4_table()` extended to all settings. Columns: target and held-out repaired,
  exaggeration, exception retention, hardening, utility, malformed rows.
- **Facts:**
  - "C, 20 rules" AUROC is within −0.008 to +0.009 of B;
  - malformed rows fall in 6 of 7 settings, for example Adult 10.0% → 2.2% and Hotel 7.7% → 1.6%;
  - on Bank 6k they stay at about 1.1% (B 1.09%, "C, 20 rules" 1.13%).

**8.11 The same three rules after Stage C**
- **Component:** deck 1's §5.3 figure, redone with "C, 20 rules" on Adult seed 0, from that run's per-rule
  scores (`runs/adult/phase1/scores/C_greedy20_model_s0/score.json`).

**8.12 Fixing after sampling, or training it in**
- **Lead:** "Re-weighting and re-sampling B's own rows (D3) matches the rules more closely, but it repeats
  rows and has to be redone for every table. Stage C changes the model."
- **Component:** booktabs table, one row per setting:

| setting | D3: target | D3: held-out | D3: repeated rows | "C, 20 rules": target |
|---|---|---|---|---|
| Adult | 99% | 65% | 27–28% | 59% |
| Bank | 96% | 4% | 25–36% | 52% |
| Hotel | 89% | 23% | 36–55% | 46% |
| ACS Income | 101% | 22% | 17–19% | 74% |
| Census-KDD | 97% | 35% | 35–46% | 59% |
| Adult, 6k | 92% | −9% (seed 2: −106%) | 21–36% | 53% |
| Bank, 6k | 88% | 9% | 48–80% | 25% |

- **Sources:** D3 scores in `runs/<d>/phase1/scores/D3_s*`; repeated rows from
  `results/ar/<d>/phase2/posthoc_efficiency.csv` (`duplicate_share`).
- **Build-time item:** compute the same repeated-row share for the real rows, A, B and "C, 20 rules" with
  the same function, so the comparison is fair.

### 9 · What we can claim
- **Component:** `.claims`. Big numbers on the left ("C, 20 rules" per setting, target rules); statements on
  the right:
  1. **ReTabSyn's RL stage damages the rules on all 8 settings:** 3.1–7.2× the floor, with 12–49% of soft
     rules hardened, while its utility gain appears in 3.
  2. **"C, 20 rules" repairs about half of it** (25–74%, mean 53%), keeps utility within ±0.009, and
     reduces malformed rows.
  3. **Limits:**
     - A, with no RL, is still closer to the real rules than C on every setting;
     - the repair is smallest on Bank 6k (25%);
     - held-out rules are mixed (−1% to 44%);
     - re-weighting B's output (D3) gets closer, at the cost of repeated rows.

### 10 · Next steps
- **Component:** `ol.next`:
  1. **Mushroom's Stage C:** training now; its results will be added to 8.6, 8.9 and 8.10.
  2. **Data size, your suggestion of 11-05:**
     - 3k / 6k / 9k / 12k training rows;
     - 6k against the full pool (36,177 Adult, 36,168 Bank; there is no 40k after the test split);
     - 1–2 seeds;
     - PLANNED, NOT RUN. It needs disk space first (about 17 GB per 6k setting).
  3. **A science-domain dataset,** if that is what was meant.
  4. **Held-out rules:** why the repair does not always carry over.
  5. **Writing the paper,** later.

---

## Backup

**B.1 Questions we expect** (`dl.qa`, two columns):
- **"Why not just use A?"** A keeps the rules better. B is what people use for its classification gain;
  Stage C repairs B and keeps that gain where it exists.
- **"Is DPO really RL?"** It solves the same objective as RLHF, from pairs instead of a reward model
  (7.4, 7.6).
- **"Why 20 rules?"** With hundreds of rules, raking puts nearly all the weight on a few rows. Twenty rules
  keep the weights spread and repair more (8.9).
- **"Are the datasets cherry-picked?"** Every dataset we ran is shown. The two that failed the rule
  requirement before any model ran (diabetes, BRFSS) are listed in `status.md` §2.7.

**B.2 Full number tables:** every measure, per setting, per seed.
