# Adult FD Baseline

**What I did.** Trained GReaT (GPT-2) on UCI Adult — 1,600 rows — then generated 20,000
synthetic rows at each of three temperatures and checked whether they obey the rule
`education → education-num` (16 fixed pairings, e.g. `Bachelors` must go with `13`). The
model is never told this rule exists.

**Violations**

| Temperature | Violations | Rate | Malformed rows |
|---|---|---|---|
| 0.7 | 3 / 19,995 | 0.015% | 0.42% |
| 0.8 | 2 / 19,985 | 0.010% | 1.11% |
| 1.0 | 20 / 19,928 | 0.100% | 4.25% |

I also measured how much probability the model puts on *wrong* values when asked directly
(prompt cut off at `education-num is ___`, 400 held-out rows): **8.25e-05**, i.e. 99.99%
on the correct answer. Same at all temperatures — it reads the model's probabilities, not
its samples.

Synthetic data quality is fine throughout: F1 0.61, AUROC 0.83 training on synthetic and
testing on real.

**Finding.** The rule is too easy to be a test — 16 pairings seen ~100 times each is a
lookup table, and the model memorised it. No headroom to show an improvement from the
FD-enforcement method.

**Next.** Moving to a university course dataset where the determined value is a precise
number (`794541.46` — five tokens that must all be right, vs one digit for Adult). It also
has a second, easy rule with the same determinant, as a control.
