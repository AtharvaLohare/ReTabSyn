# Project history, Oct 12 – Dec 3, 2026

This page condenses the long Claude Code thread "main_results_thread" (Oct 12 – Dec 3, 241 messages from Atharva), saved before the thread was deleted on 2026-12-13. Every decision, with its evidence, is in the decision log, `status.md` §7. This page is the short version, plus what lived only in the conversation. The plain-language explanations given in the thread are in [`explanations.md`](explanations.md).

## 1. What happened, in order

| When | What |
|---|---|
| Oct 12–24 | **Build finished (roadmap B3–B5).** SLURM pipelines (`slurm/ar/run_phase1.sh`, `run_phase2.sh`), smoke runs, `RUNBOOK.md`, preregistration tags. Vanilla B crashed on Adult (Q14); fixed with the opt-in flag `--allow_degenerate_perturbation`. |
| Oct 24–26 | **First real Adult runs.** The published ReTabSyn DPO (B) broke the row format: it drops the `", "` separator (vanilla quirk #1, Q16). Fixed with the opt-in flag `--join_with_separator`; the broken B was kept as a finding (`B_quirk1`). Even fixed, B made the rules worse than A. |
| Oct 26–27 | **The first C repaired nothing.** B changes how many rows of each kind get generated; a pair that changes one value inside a row cannot fix that. New C ("C-joint"): whole-row pairs, with raking weights so the preferred rows match the real rule confidences. Tuned on seed 0, checked against a coin-flip control. D3 was ruled out ("i dont want D3 but something in C to work"). |
| Oct 28 | **Gates became notes, not deciders.** C-joint became method C. Bank added. Mentor's questions: keep rules with confidence ≥ 0.8? Mine on the 1,000 rows or on all rows? |
| Oct 29 | Deck 1, progress review (`docs/ar/slides/`). |
| Oct 30 – Nov 3 | **Professor's feedback, v2:** 6,000 real rows without SMOTE (`_n6000`), and C on 20 rules (first picked by leverage, then the 20 rules B damages most). Results: `results/results_v2.md`, `report_v2.md`. |
| Nov 5–9 | Deck 2. Search for datasets where the method should work better. **Six datasets** (adult, bank, hotel, acs_income, census_kdd, credit_default; mushroom dropped) × {1,000 + SMOTE, 6,000 real}, C on all rules and on 20 rules: all 12 settings complete on Nov 9 (commit `cb61cc0`). Deck 3 on Nov 7. |
| Nov 24 – Dec 3 | **The ReTabSyn paper's datasets:** bean, churn, htru2, magic, shoppers (both sizes), obesity, wilt (1,000 only): 12 settings, A/B/C only. The disk filled on Nov 30 and killed jobs. A cron watcher (`~/.ar_watch/`) then relaunched broken chains and pushed results. Cluster maintenance on Dec 3. |

## 2. Where things are

- **Adult + Bank, original setting:** `docs/ar/results/results.md` (also on branch `exp/ar-mining`, as `docs/ar/results.md`).
- **v2 (6,000 rows, 20 rules):** `docs/ar/results/results_v2.md`, `docs/ar/report_v2.md`.
- **Six datasets × two sizes:** `results/ar/<dataset>/`, the decision log (Nov 6–9), deck 3's data `docs/ar/slides/deck/data_v3.json`.
- **Paper datasets:** `docs/ar/results/results_paper_datasets.md`, per seed in `results/ar/paper_datasets_abc.csv`.
- **Decks:** `docs/ar/slides/` (read `STYLE.md` first). Posters: `docs/ar/poster/`, `docs/ar/poster2/` (not committed).
- **Branches:** `exp/ar-mining` (the first round, Adult and Bank), `exp/ar-v2` (everything since).

## 3. Your standing instructions

- Gates are notes, not deciders: run every stage and report each verdict in one line (Oct 28).
- A, B, C only; no D anywhere (Nov 28).
- Paper datasets: C on all rules only; "20 rules" dropped for now (Dec 2).
- Nothing in the repo beyond what was asked (Dec 2).
- Commits are Atharva's only, with no Co-Authored-By lines. Commit after every step (Dec 13).
- Short, plain answers with numbers.

## 4. Where things stood on Dec 3, and what changed by Dec 13

- **Paper datasets, unfinished:** A and B fully scored for 9 settings; shoppers has seeds 0–1 only; bean_n6000 and shoppers_n6000 have nothing yet. C trained only for churn (3 seeds), scored on seed 0 only. See `results/results_paper_datasets.md`.
- **shoppers seed 2:** B's sampling segfaults (exit 139), 4 times, at the same batch on two different GPUs. Diagnosis jobs were queued but never ran.
- **The Dec 3 maintenance rebuilt SLURM.** The partition `cse-ai-gpu-all` no longer exists. New partitions: `dgxv100` (dgx-v100-01), `dgxp100` (dgx-p100-01), `p100-standalone` (cse-node010–012, P100) and `all-nodes`. Old jobs and job history are gone. The 15 job scripts in `slurm/ar/` (plus `slurm/pretrain.sbatch`, `CLAUDE.md` and `RUNBOOK.md`) still name `cse-ai-gpu-all` and must change before the next run.
- **Watcher:** its cron line is gone; `~/.ar_watch/` was deleted on 2026-12-13; its table script is now `results/ar/paper_datasets_abc_table.py`.
- **Disk (Dec 13):** the FD archive and 1.5 GB of repo leftovers deleted; 115 GB free. Kept: the B models C needs, churn's C models, and shoppers' seed-2 A model.
- **Open:** delete the two Gemma GGUF files (24 GB) and `~/ollama-models` (17 GB)?
