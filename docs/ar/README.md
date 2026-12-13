# docs/ar: map of the association-rule calibration (CaRTS) documents

Start with `OVERVIEW.md` for the idea, `notes/explanations.md` for the concepts, and `notes/history.md` for what happened.

## The idea and the story

| File | What it is |
|---|---|
| `OVERVIEW.md` | What we added to ReTabSyn, in plain terms, with the architecture |
| `notes/explanations.md` | The questions asked during the project (seeds, gates, model vs default, why the first C failed, raking, SMOTE, 20 rules), answered plainly, with sources |
| `notes/history.md` | What happened from Oct 12 to Dec 3, where everything is, standing instructions, the state at the end |

## The rules of the experiment (binding; read by Claude Code first)

| File | What it is |
|---|---|
| `protocol.md` | Exact procedures. §1 holds every setting (S01–S82) |
| `research_spec.md` | Objective, hypotheses, the method and its maths |
| `roadmap.md` | Build phases and their completion criteria |
| `datasets.md` | Dataset card format, and each dataset's facts and decisions |
| `RUNBOOK.md` | The commands to run Phase 1 and Phase 2 |
| `status.md` | Where things stand: §1 snapshot, §2 evidence, §6 open questions, §7 decision log (newest first) |
| `notes/prompts.md` | The original Claude Code prompts from the Oct 11 handoff |

## Results write-ups

| File | Round |
|---|---|
| `results/results_preface.md` + `results/results.md` | Round 1: Adult and Bank, 1,000 rows + SMOTE (tag `results-v1-adult-bank`) |
| `results/results_v2_preface.md` + `results/results_v2.md` | v2: Adult and Bank, also with 6,000 real rows, C and C_top20 |
| `report_v2.md` | The v2 report |
| `results/results_paper_datasets.md` | The ReTabSyn paper's datasets: A, B, C (unfinished; generated from the scores) |

The six-dataset round (Nov 6–9) has no single write-up. Its numbers are in `../../results/ar/<dataset>/`, `status.md` §2.38–2.44 and `slides/deck/data_v3.json`.

## Written by the pipeline, one folder per dataset

`<dataset>/gate2.md` (Gate 2 note) and `<dataset>/phase2.md` (go/no-go note), for example `adult/`, `bank_n6000/`, `churn/`. The code writes these paths, so they stay where they are. Machine-readable results are in `../../results/ar/<dataset>/`.

## Presentations

| Folder | What it is |
|---|---|
| `slides/` | The three professor decks (HTML) and their generators. Read `slides/STYLE.md` first |
| `poster/`, `poster2/` | The A1 posters (not committed) |

## Moved on 2026-12-13

| Old path | New path |
|---|---|
| `docs/ar/results.md` | `docs/ar/results/results.md` |
| `docs/ar/results_preface.md` | `docs/ar/results/results_preface.md` |
| `docs/ar/results_v2.md` | `docs/ar/results/results_v2.md` |
| `docs/ar/results_v2_preface.md` | `docs/ar/results/results_v2_preface.md` |
| `docs/ar/results_paper_datasets.md` | `docs/ar/results/results_paper_datasets.md` |
| `docs/ar/prompts.md` | `docs/ar/notes/prompts.md` |
| `docs/ar/history.md` | `docs/ar/notes/history.md` |

Older entries in `status.md` still name the old paths. The decision log is append-only, so they were left as written; use this table.
