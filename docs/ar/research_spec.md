# Research specification: calibrated association-rule structure in ReTabSyn

Design status: final as of 2026-10-11, from the Claude web research conversation.
- This file defines the question, the hypotheses and the method.
- `protocol.md` defines the procedures and settings, and holds the metric formulas (§7).
- `status.md` holds the evidence so far and the decision log.

## 1. Objective

The study asks two things:
1. Do ReTabSyn-style synthetic tables preserve the **strength** of value-level associations between columns?
2. If not, can a DPO stage repair that strength without erasing legitimate exceptions, better or more cheaply than reweighting the samples afterwards?

Example (REFERENCE numbers): in Adult, 88.8% of the married-civ-spouse rows in the test split are male. The other 11.2% are wives, who are legitimate exceptions. A good synthetic table should say about 89%:
- not 100%, which would erase the exceptions;
- not 70%, which would weaken the association.

**Datasets.** One codebase serves every dataset; everything dataset-specific lives in a dataset card (`datasets.md`, `protocol.md` §13). Adult is the reference dataset and runs first. Further datasets (recommended: diabetes_UCI, then BRFSS) run the same procedure with their own gates, and each result is reported for its own dataset.

## 2. Background and why this direction

### 2.1 ReTabSyn in brief
- **GReaT** fine-tunes GPT-2 on rows serialized as "col is value, col is value, …", with a random column order at every training step. It can therefore generate columns in any order.
- **ReTabSyn** has two stages:
  - It uses GReaT as the reference model, trained on real rows plus SMOTE-style rows when data is small.
  - It then runs a DPO-Positive stage on pairs built without an oracle:
    - Type I: replace the label with another label.
    - Type II: perturb one column of a correlated column pair.
- **Loss:** sigmoid DPO (β = 0.1) plus λ · max(0, log π_ref(chosen) − log π(chosen)), with λ = 0.1. In the code, this penalty is added outside the sigmoid.
- **What it targets:** P(y | X), measured by ranking utility (AUROC), and pairwise associations. All its utility metrics are rank-based, so over-confident or flattened conditionals would not show up in them.

### 2.2 Why not functional dependencies (abandoned)
An FD A → B is a property of **pairs of rows**: rows with the same A must have the same B. Row-level DPO pairs can only make P(B | A, rest) peaked. Three things then work against table-level consistency:
- errors compound across repeated A values;
- results depend on the column order used at sampling, since GReaT is any-order;
- small samples produce spurious FDs.

The earlier FD attempt was unreliable. It is out of scope: do not build on it or compare with it.

### 2.3 What makes a property DPO-friendly
A property suits row-level DPO pairs when:
1. it can be checked on a single row;
2. clearly wrong one-cell edits can be built from real rows;
3. such an edit isolates the property;
4. the conditionals DPO edits are the ones used at sampling;
5. no cheap verifier or repair exists for newly generated rows. If one exists, rejection sampling or repair already solves the problem.

How the candidates fare:
- **Hard single-row rules** meet 1–4 but fail 5.
- **Distribution-level statistics** fail 1.
- **Soft association strength** meets 1 and 2 partly, and meets 5: no row-level check can tell whether a table says "89%".

### 2.4 Out of scope for now
Other directions were considered and are not pursued here:
- interaction-aware Type II;
- subgroup Type I;
- anti-memorisation pairs;
- regression targets as a DPO objective (a dataset whose target is numeric can still be audited; its utility is R², `protocol.md` §7.3);
- fairness.

## 3. Research questions and hypotheses

- **RQ1 (audit).** Are validated soft association rules calibrated in samples from GReaT (A) and vanilla ReTabSyn (B)? Does ReTabSyn's DPO stage change their calibration?
- **RQ2 (method).** If they are miscalibrated, can a calibration-DPO stage (C) fix them better or more cheaply than post-hoc raking (D2, D3)?
- **RQ3 (secondary).**
  - How much does the default sampler (temperature 0.7, top-k 50) distort association strength on its own?
  - Do held-out rules, which are never targeted, move when target rules are calibrated?

**H0 (audit hypothesis).**
- **Claim:** on Adult (and, with the same code, on each further dataset in `datasets.md`) with N = 1,000 training rows, rule confidences in model-distribution samples (temperature 1, top-k off) of A and/or B deviate from the untouched test split by more than the 1,000-row sampling floor. They do so either with a consistent direction, or with exceptions lost or inflated.
- **Test:** Gate 2 (`protocol.md` §9) puts this into practice, separately for each dataset.
- **Note:** the audit can come out either way, and it can differ between datasets. A null result is a result.

**H1 (method hypothesis).** Tested only if Gate 2 says GO. C must do all of the following:
- (a) close ≥ 50% of B's gap to the floor on target rules;
- (b) keep exception retention within [0.8, 1.25];
- (c) lose ≤ 0.01 AUROC;
- (d) not worsen privacy;
- (e) beat D2/D3 on at least one of these: rows generated per kept row, duplicate share, or held-out-rule error.

The go/no-go table (`protocol.md` §11) puts this into practice.

**Not assumed:**
- that ReTabSyn over-sharpens;
- that DPO beats rejection sampling or raking;
- that soft rules should be turned into hard ones.

## 4. Definitions

- **Transaction view.** Used for mining and scoring only; the generator still trains on and produces normal rows.
  - Every row becomes a set of items "column=value".
  - Numeric columns are binned, with edges fitted on the 1,000 training rows and then frozen.
  - Columns named in the dataset card are excluded from this view, and so are near-constant columns. On Adult the excluded columns are `fnlwgt` (a census sampling weight) and `education-num` (an exact 1:1 recoding of `education`).
- **Rule A → b.**
  - A is a set of 1–2 items.
  - b is one item from a column that is neither the target (Adult: `income`) nor already in A.
  - The target may appear in A.
- **Support, confidence and lift.**
  - support(S) is the share of rows that contain every item in S.
  - confidence(A → b) = support(A ∪ {b}) / support(A).
  - lift = confidence / support({b}).
- **Validated rule.** Found on the 500-row mining half, then significant on the 500-row validation half (one-sided Fisher exact test, Holm-corrected, α = 0.05).
- **Target t_k.** The rule's confidence on all 1,000 training rows. It is frozen, and it is never computed on the test split.
- **Hard and soft rules.** A rule is hard if t_k ≥ 0.98, otherwise soft. Only soft rules are calibration targets.
- **Forbidden pair.** Two items from different columns that never co-occur in either half, although independence predicts at least 5 co-occurrences, and the absence is statistically confirmed. "Forbidden" means very rare, not impossible: 0.63% of real test rows contain one (REFERENCE).
- **Target and held-out rules.**
  - Soft rules are split by consequent column.
  - Held-out rules never receive pairs or raking weights.
  - They are not unseen data: the generator trains on the same 1,000 rows.
- **Floor.** The metrics of the 1,000 real training rows themselves, scored against the test split. No model trained on those rows should be expected to beat it.
  - The floor is not zero.
  - Rules are selected for looking strong in the training rows, so their training confidences overstate the population values (winner's curse).
  - REFERENCE floor at seed 0:
    - target rules: wMAE 0.030, exaggeration +0.012;
    - held-out rules: wMAE 0.029, exaggeration +0.022.
- **Truth for scoring.** Confidences on the dataset's test split (Adult: 9,045 rows).
- **Model setting and default setting.** Two ways of sampling the same model:
  - model setting: temperature 1.0, top-k off, top-p 1.0;
  - default setting: temperature 0.7, top-k 50 (the vanilla sampler).

## 5. Why calibration, not enforcement: the 90/10 analysis

DPO does not learn a probability. It learns a change in log-odds relative to the reference model.

Take one context with two values b and b′, and pairs that prefer b over b′ in proportion p. The sigmoid DPO loss is then minimised at:

```latex
\operatorname{logit}\pi^{*}(b) = \operatorname{logit}\pi_{\mathrm{ref}}(b) + \frac{\operatorname{logit}(p)}{\beta}
```

So "90% of pairs prefer the consequent, 10% prefer the exception" counts the reference model's knowledge a second time, then multiplies it by 1/β. With β = 0.1, the odds are multiplied by 9^10 ≈ 3.5 × 10^9, and the rule becomes hard.

**Residual soft labels** fix this. Let s be the model's current confidence, measured on its own samples at temperature T, and t the target. Then:

```latex
\lambda = T\,\big[\operatorname{logit}(t) - \operatorname{logit}(s)\big], \qquad q = \sigma\big(\beta\,|\lambda|\big)
```

Build one pair per context:
- chosen = the value whose probability must rise;
- soft label = q.

At the optimum the log-odds move by logit(q)/β = |λ| exactly, so the model lands on t for any β. The DPO-Positive penalty is inactive at that optimum, because the chosen value's probability rises.

TOY evidence (`status.md` §2.2):
- residual soft labels gave 0.900000 in all 6 settings;
- 90/10 pairs gave 0.950–1.000.

**Temperature and top-k matter on their own.**
- Sampling a calibrated p at temperature T gives p^{1/T} / (p^{1/T} + (1 − p)^{1/T}). At T = 0.7, a true 0.90 becomes 0.958.
- Top-k truncation (transformers' default is 50, and be_great never sets it) sharpens rare values further.
- The audit therefore measures the model setting and the default setting separately. Gate 2 uses the model setting.

**What λ and q are not:**
- λ is a log-odds correction used for training. It is not a probability, and it is not the exaggeration metric.
- q is not the target probability, and it is not a fraction of pairs.

## 6. Method C: calibration DPO (Phase 2, only after GO)

C has two stages:
- Stage 1 is vanilla ReTabSyn (B).
- Stage 2 starts from B and uses a frozen copy of B as the reference.

1. **Measure.** Sample a 30,000-row pool from B in the model setting.
2. **Solve jointly.** Rake the pool on all target rules. Raking means iterative proportional fitting:
   - Inside each rule's region, rescale the rows with b and the rows without b so the weighted confidence equals t_k, keeping the region's total weight.
   - The accumulated log tilt for each rule is λ_k.

   Raking is also the basis of baselines D2 and D3. C and D2 apply the same correction; C trains it into the model, while D2 applies it after sampling.
3. **Per row.** For each real training row and each consequent item:
   - λ_row = Σ λ_k over the target rules whose region contains the row and whose consequent is that item;
   - clip λ_row to [−3, 3];
   - skip the row if |λ_row| < 0.05.
4. **Pairs.** Built from real rows only, never SMOTE rows. The dominant rule is the one with the largest |λ_k|.
   - If λ_row > 0, the row has b. Chosen = its real value b. Rejected = an exception value observed in the dominant rule's region.
   - If λ_row < 0, the row is a real exception. Chosen = its real value. Rejected = b, taken as a consequent value from the dominant rule's region.
   - In both cases q = σ(β|λ_row|), with β = 1.
   - At most 400 pairs per consequent item.
5. **Serialize.**
   - Prompt: all other columns in random order, joined by ", " and ending with ",".
   - Completion: " column is value".

   This reproduces GReaT's own token sequence. Vanilla ReTabSyn pairs lack the ", " where prompt and completion meet.
6. **Loss per pair.**

   ```latex
   L = -q\log\sigma(\beta m) - (1-q)\log\sigma(-\beta m) + \lambda_{\mathrm{reg}}\max\big(0,\ \log\pi_{\mathrm{ref}}(c) - \log\pi(c)\big)
   ```

   - m = [log π(c) − log π(r)] − [log π_ref(c) − log π_ref(r)].
   - λ_reg = 0.1.
   - With q = 1 this is exactly ReTabSyn's DPO-Positive loss.
7. **Re-measure** on a fresh model-setting sample. One round only: no second round of pair building or training (S75, user, 2026-10-11).

**Worked example (REFERENCE numbers).** Rule {marital-status=Married-civ-spouse} → {sex=Male}, with target t = 399/460 = 0.8674.

| | B's samples give s = 0.98 | B's samples give s = 0.80 |
|---|---|---|
| λ | 1.8781 − 3.8918 = −2.0137 | +0.4918 |
| q | 0.8822 | 0.6205 |
| Pairs come from | the 61 married women in the training rows | the 399 married men |
| Chosen | " sex is Female" | " sex is Male" |
| Rejected | " sex is Male" | " sex is Female" |

### 6.1 Check first: the lever problem
- **The problem.** For many target rules, another context column nearly fixes the consequent.
  - For Married → Male, `relationship` fixes `sex` for 98% of region rows.
  - The rule-level confidence is then mostly the **mix** of that determining column (husbands versus wives).
  - Pairs on the consequent column cannot move that mix.
- **REFERENCE diagnostic:** this applies to 30 of the 67 target rules at seed 0.
- **What to do.** Phase 2 starts with a lever check (`protocol.md` §10.1). If the error sits in the mix, adapt the method together with the user. Options:
  - LHS-only prompts;
  - pairs on the determining column;
  - whole-row pairs.

## 7. How this differs from ReTabSyn's Type I/II

At the level of a single update, every pair here edits one column's conditional given the rest of the row, exactly like Type I/II. What is different:
- **The target is a table-level statistic.** A confidence is an average of P(b | x) over a region.
- **It has a numeric target with two-sided error.**
- **Direction and size come from the measured gap** between model and data.
- **Many overlapping targets** across non-label columns form a joint calibration problem.
- **Real exceptions can be the chosen side.**

The contribution is the calibration construction and the audit, not the rule-shaped pair. Do not claim novelty for multi-column rules as such.

## 8. Risks the protocol must handle

- **Any-order generation.** Pairs train the conditional with the consequent written last, but sampling may write the consequent earlier. The sampler logs generation order.
- **Sampler settings.** Temperature 0.7 and top-k 50 distort association strength on their own.
- **Target noise and selection bias.**
  - 1,000-row targets carry sampling noise: Married → Male has a Wilson interval of 0.833–0.895.
  - Rule selection inflates training confidences.
  - Always compare against the floor, never against zero.
- **Spurious or unstable rules.** Holdout validation with Holm correction handles most of this. Even so, 3 of the "hard" rules found on 1,000 rows are soft in the test split.
- **DPO over-optimisation and diversity loss.** Track exception retention, the hardening rate and DCR.
- **Post-hoc raking is a strong baseline.** In the STAND-IN test it reached the floor on target rules, at about 8% acceptance.
- **SMOTE behaviour on Adult.**
  - With 9 categorical columns, most SMOTE buckets probably hold a single row, so SMOTE may mostly copy real rows. This has not been measured.
  - Vanilla DPO pairs include SMOTE rows.
  - Record the copy share.
- **SMOTE behaviour on other datasets.** SMOTE treats a column as categorical only if it is stored as text. Categories stored as numbers (as in BRFSS) would be interpolated into codes that do not exist. The profiler measures this, and the card's `text_codes` field can prevent it (`protocol.md` §13 G2, G5).

## 9. Positioning for the write-up

- **Closest prior work:** *Calibrating Generative Models to Distributional Constraints* (Smith, Diamant, Trippe; ICML 2026; arXiv 2510.10020; code github.com/smithhenryd/cgm).
  - It fine-tunes generators to meet many distribution-level moment constraints, staying close to the base model in KL divergence.
  - A rule-confidence target is such a constraint: E[1_A (1_b − t)] = 0.
  - Expect reviewers to ask "why not CGM-relax?". It is a candidate extra baseline (open question, `status.md` §6).
- **Related methods:**
  - *A Distributional Approach to Controlled Text Generation* (Khalifa, Elsahar, Dymetman; ICLR 2021): pointwise and distributional constraints, with KL to the base LM.
  - *Post-processing Private Synthetic Data for Improving Utility on Selected Measures* (Wang et al.; NeurIPS 2023): resampling weights that meet chosen statistics. This is the post-hoc counterpart of D2/D3.
  - Inverse frequent itemset mining (e.g. Wang and Wu, arXiv 1207.5466): generating data that matches given itemset supports. The approximate problem is NP-complete.
  - ReFine (Jiang et al., arXiv 2509.09960): if–then rules extracted from trees are put into LLM prompts, then samples are filtered. It uses rules, but with no fine-tuning and no calibration target.
- **Constraint-focused tabular work:**
  - CuTS (Vero et al., ICML 2024);
  - C-DGM (Stoian et al., ICLR 2024);
  - DRL (Stoian and Giunchiglia, ICLR 2025);
  - PAFT (FD-aware column ordering);
  - Umesh et al. 2025 (FD and logical-dependency preservation).
- **DPO behaviour:**
  - Azar et al., AISTATS 2024: IPO; DPO over-fits deterministic preferences.
  - Kirk et al., ICLR 2024: RLHF reduces output diversity.
  - Furuta et al., NeurIPS 2024: soft preference labels and conservative DPO.
  - Tajwar et al., ICML 2024: on-policy data and negative gradients.
  - Razin et al., ICLR 2025: likelihood displacement.
- **Novelty.** No paper was found that uses validated association statistics as DPO calibration targets for a tabular generator. That is search evidence only, not proof of novelty.

### 9.1 Where the metrics come from (added 2026-11-02, after the professor's question)

Two kinds of metric are used. Say plainly which is which in the write-up.

**Standard pieces, used as defined in the literature:**
- **Support, confidence and lift:** Agrawal, Imieliński and Swami, SIGMOD 1993. Lift as "interest": Brin, Motwani, Ullman and Tsur, SIGMOD 1997. Leverage, which ranks C_top20's rules: Piatetsky-Shapiro 1991, and the default ranking in k-optimal rule discovery (Webb and Zhang, DMKD 10:39-79, 2005). Surveys of rule-interest measures: Tan, Kumar and Srivastava 2004; Geng and Hamilton, ACM Computing Surveys 2006.
- **Mining and validation:**
  - FP-growth (Han, Pei and Yin, SIGMOD 2000).
  - Finding rules on one half and testing them on the other with a Fisher test and a multiple-comparison correction (Webb, "Discovering significant patterns", Machine Learning 68:1-33, 2007); Holm 1979; the Wilson interval (1927).
  - A two-condition rule must beat its one-condition parts, the "minimum improvement" constraint (Bayardo, Agrawal and Gunopulos, DMKD 2000).
  - Closed itemsets (Pasquier et al. 1999; Zaki, KDD 2000) were considered and not used: on a 500-row mining half they mostly cut rules by chance (`status.md` §2.33).
- **Utility:** train on synthetic, test on real (Esteban, Hyland and Rätsch 2017); ECE (Naeini, Cooper and Hauskrecht, AAAI 2015; Guo et al., ICML 2017); the Brier score (1950).
- **Privacy:** distance to closest record (Park et al., PVLDB 2018, table-GAN); the exact-copy share.
- **Fidelity:** Shape and Trend as defined in SDMetrics (KS statistic, total variation distance).
- **Re-weighting:** raking / iterative proportional fitting (Deming and Stephan 1940); the effective sample size (Kish 1965).

**Our own metrics, built from those pieces:**
- **wMAE of rule confidence** is a calibration error in which each rule's region plays the role of a probability bin: |synthetic % − real %|, weighted by the share of rows in the region, as ECE weights its bins. The closest theory is multicalibration (Hébert-Johnson, Kim, Reingold and Rothblum, ICML 2018): calibration on many overlapping subgroups at once.
- **The logit slope** is the calibration slope of clinical prediction models (Cox 1958; Van Calster et al. 2019).
- **Exaggeration** (signed error, with the sign set by the direction of the association), **exception retention**, the **hardening rate** and the **floor** as a named yardstick are defined here. They are motivated by DPO's known tendency to make preferences deterministic (Azar et al. 2024) and to reduce diversity (Kirk et al. 2024).

**Prior evaluation of synthetic data with association rules:**
- Baowaly et al., JAMIA 2019 (medWGAN / medBGAN), used association-rule mining as one evaluation of synthetic health records.
- That family of evaluations mines rules on real and on synthetic data and reports how many appear in both (overlap, precision and recall of the rule sets).
- Closest and newest: Yang, Yang, Bai and Wang, "Explain the Synth: Interpretable Evaluation of LLM Data Synthesis", ACL 2026. It compares rules from real and LLM-generated tables and labels relationships preserved, weakened, removed or introduced. Only its abstract was read (2026-11-02). It must be cited and compared with in the related work.

**Why new metrics were needed:** a presence test asks "is the rule still there?". Under it, a rule that goes from 89% to 100% still passes, even though every exception has been erased. Ours asks whether the percentage is right compared with what the real training rows achieve, which is exactly what DPO breaks.
