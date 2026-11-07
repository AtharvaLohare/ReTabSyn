# Datasets: cards, facts and open decisions

The code is dataset-agnostic. It reads everything dataset-specific from a **dataset card**, `configs/ar/datasets/<name>.yaml` (protocol S09). This file defines what a card holds and gives each dataset's facts, proposed values and open decisions. The generic rules every dataset follows are in `protocol.md` §13.

Facts below come from `markdowns/main_repo_audit.md` §3–§4 unless marked otherwise. "Proposed" values are suggestions. Each dataset's open decisions are settled with the user in Prompt 3 (later datasets: Prompt 7; Adult's in Prompt 1).

## 1. What a dataset card contains

| Field | Meaning | Adult value |
|---|---|---|
| `name` | Used in folder names and tags | `adult` |
| `role` | `reference`, `study` or `pipeline-check` | `reference` |
| `status` | `DRAFT` or `CONFIRMED` (protocol §13 G10) | `DRAFT` until Prompt 1 |
| `source` | File(s) in reading order, sha256, reader options, NA markers (`na_values`, global or per column), value fixes (per column: a value map, or a suffix to strip) | `adult.zip`: `adult.data` then `adult.test`, no header, skip the first line of `adult.test`, `skipinitialspace`, "?" = NA, strip the trailing "." from `income` (protocol S02–S03) |
| `columns` | Generator column order. The first column is the start column; the last is the target | The 15 UCI columns, `age` first, `income` last |
| `types` | Every column, numeric or categorical (S15). Explicit in a CONFIRMED card; the profiler drafts it | Numeric: `age`, `fnlwgt`, `education-num`, `capital-gain`, `capital-loss`, `hours-per-week`. The rest categorical |
| `target_type` | `binary` (with `positive_class`), `multiclass` (with the class order) or `regression` | `binary`, positive class `>50K` |
| `target_classes` | Optional map `{old: new}` that merges, renames or drops target classes. `new: null` drops that class, and **a value the map does not list is dropped too**, which is why the map names the classes it keeps (protocol §7.3). For a `multiclass` target the class order is the order in which the kept values first appear in this map, so a multiclass card spells it out even when it renames nothing | none |
| `drop_columns` | Columns removed from the dataset entirely (leakage, identifiers) | none |
| `transaction_exclude` | Columns kept in the generator table but left out of the transaction view (weights, recodings, derived columns) | `fnlwgt`, `education-num` |
| `text_codes` | Categorical columns stored as numbers that are written as text codes (`c2` for 2.0) in every table, so that the vanilla code treats them as categorical (protocol S17, §13 G2) | none (Adult's categorical columns are already text) |
| `split` | `test_size`, `random_state`, `n_train`, and optionally `n_aug`: the SMOTE rows vanilla adds (its `--N_aug`; absent = the dynamic -114514 of S33, 0 = no SMOTE). `n_aug` was added on 2026-11-02 for `adult_n6000` (user) | 0.2, 42, 1,000 (no `n_aug`) |
| `expected` | Counts checked at data preparation, plus REFERENCE values where they exist | protocol §3.3 and §4.8 |

**Adult card, as YAML** (field names as above; Claude Code may adjust the nesting, but keeps the field names):

```yaml
name: adult
role: reference
status: DRAFT            # written as CONFIRMED in Prompt 2: the values below were confirmed by the user on 2026-10-11
source:
  files:
    - path: datasets/adult/data/adult.zip
      sha256: 7537312dd56c2b98035880805ce99e68183a30ee468aa5329d6df0fbb3cc21bb
      members: [adult.data, adult.test]        # read in this order
  reader: {header: none, skipinitialspace: true, skip_first_line: [adult.test]}
  na_values: ["?"]
  value_fixes:
    - {column: income, strip_suffix: "."}
columns: [age, workclass, fnlwgt, education, education-num, marital-status, occupation,
          relationship, race, sex, capital-gain, capital-loss, hours-per-week, native-country, income]
types:
  numeric: [age, fnlwgt, education-num, capital-gain, capital-loss, hours-per-week]
  categorical: [workclass, education, marital-status, occupation, relationship, race, sex,
                native-country, income]
target_type: binary
positive_class: ">50K"
target_classes: null
drop_columns: []
transaction_exclude: [fnlwgt, education-num]
text_codes: []
split: {test_size: 0.2, random_state: 42, n_train: 1000}
expected:
  raw_rows: 48842
  rows_with_na: 3620
  clean_rows: 45222
  class_counts: {"<=50K": 34014, ">50K": 11208}
  pool_rows: 36177
  test_rows: 9045
```

### 1.1 How a card goes from DRAFT to CONFIRMED
1. Claude Code writes the DRAFT card from this file.
2. The profiler (protocol §13 G5) reports:
   - Part A, per-column value counts on the whole source file, for the row-level decisions (NA markers, value fixes, the target definition);
   - Part B, on the pool only, for the column-level decisions (types, `text_codes`, `drop_columns`, `transaction_exclude`).
3. Claude Code shows the user one list: each open decision, the profiler evidence, and a recommendation.
4. The user answers. The card becomes CONFIRMED, is committed, and the answers go in the decision log (`status.md` §7).

DRAFT cards may be used only for profiling and smoke tests.

## 2. Cards

### 2.1 adult: reference dataset (fully specified)
- **Status:** the values below were **confirmed by the user on 2026-10-11** (Prompt 1; `status.md` §6 Q1, §7). They are binding. The card file `configs/ar/datasets/adult.yaml` is written with `status: CONFIRMED` in Prompt 2 (roadmap B1).
- **Values:** the YAML above (protocol S01–S08 and S10).
- **REFERENCE checks:** the exact regression targets in protocol §4.8, `status.md` §2.1 and the profiler check in protocol §13 G5. They prove the generic code is correct, and they must keep passing after every change.
- **Open decisions:** none beyond Prompt 1's confirmation list.

### 2.1a adult_n6000: Adult with 6,000 training rows and no SMOTE (extra arm)
- **Status:** CONFIRMED on 2026-11-02 by the user's go-ahead for the professor's suggestion (`status.md` §7). Binding.
- **Values:** the adult card with four changes: `name: adult_n6000`, `role: study`, `split.n_train: 6000`, `split.n_aug: 0`. Same source, cleaning, columns, types, test split (the same 9,045 rows, byte-identical `test.csv`) and expected counts.
- **Why:** to test whether B's rule damage is a SMOTE or small-data effect. The 1,000 + 5,000 SMOTE input of `adult` is 61-67% exact copies of real rows (`results/ar/adult/phase1/floor_and_real/s*.json`); this arm gives the generator 6,000 distinct real rows at the same row count.
- **Rules (ACTUAL rule mining, 2026-11-02):** validated 279 / 279 / 288, target 151 / 89 / 229, held-out 92 / 150 / 23, Gate 1 PASS (200 / 199 / 210). `results/ar/adult_n6000/rules/`.

### 2.1b bank_n6000: bank with 6,000 training rows and no SMOTE (extra arm)
- **Status:** CONFIRMED on 2026-11-02 by the user ("start on the bank as well"; `status.md` §7). Binding.
- **Values:** the bank card with three changes: `name: bank_n6000`, `split.n_train: 6000`, `split.n_aug: 0`. Everything else is bank's, including `drop_columns: [duration]` and the sealed 9,043-row test split (byte-identical `test.csv`).
- **Rules (ACTUAL rule mining, 2026-11-02):** validated 435 / 441 / 426, target 285 / 244 / 258, held-out 95 / 132 / 104, Gate 1 PASS (348 / 333 / 311). `results/ar/bank_n6000/rules/`.

### 2.2 diabetes_UCI: study dataset (recommended second dataset)
**Facts**
- Source: `datasets/diabetes_UCI/source/diabetes_UCI.csv`. 101,101 rows, 34 columns, no `SOURCE_LABEL`, no "?" and no NaN. How it was derived from the UCI original is unknown; record its hash.
- `datasets/diabetes_UCI/data/diabetes_UCI.csv` has the same row count and target counts, plus a `SOURCE_LABEL` split (90,990 / 10,111). It is not used: the generic split replaces it.
- Columns, in order:
  - `gender` and `age` (binned, stored as text);
  - 8 count columns: `time_in_hospital`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`, `number_diagnoses`;
  - 16 single-drug columns: `metformin`, `repaglinide`, `nateglinide`, `chlorpropamide`, `glimepiride`, `acetohexamide`, `glipizide`, `glyburide`, `tolbutamide`, `pioglitazone`, `rosiglitazone`, `acarbose`, `miglitol`, `troglitazone`, `tolazamide`, `insulin`;
  - 5 combination-drug columns: `glyburide-metformin`, `glipizide-metformin`, `glimepiride-pioglitazone`, `metformin-rosiglitazone`, `metformin-pioglitazone`;
  - `change`, `diabetesMed`, and the target `readmitted`.
- First column: `gender` (3 values). Target `readmitted`: NO 54,530; >30 35,290; <30 11,281.

**Proposed values**
- Keep the column order as is.
- Types: the 8 count columns numeric; everything else categorical. The categorical columns are already text, so `text_codes` is empty and SMOTE treats them as it treats Adult's.
- `transaction_exclude`: `change` and `diabetesMed`, which are probably determined by the medication columns jointly. The profiler's multi-column determination check confirms or rejects this.
- Near-constant medication columns drop out of the transaction view automatically (S14).
- Target: multiclass, class order NO, >30, <30.
- Default split.

**Open decisions**
1. Target: keep 3 classes (recommended: no recoding), or make it binary ("<30" versus the rest)?
2. Confirm `transaction_exclude` from the profiler output.

**Risk:** rows are about 3× longer than Adult's, so GPU runs are slower. The profiler reports the token length (S46).

### 2.3 BRFSS: study dataset (more preparation)
**Facts**
- Source: `datasets/BRFSS/source/BRFSS.csv`. 349,333 rows, 26 float64 columns, no `SOURCE_LABEL`, no NaN. `DIABETE4` is in position 12 and must be moved last.
- `datasets/BRFSS/data/BRFSS.csv` has the same row count, with `DIABETE4` last and a `SOURCE_LABEL` split (314,399 / 34,934). It is not used.
- Columns: `SEXVAR`, `_AGE_G`, `_AGEG5YR`, `_AGE65YR`, `GENHLTH`, `PHYSHLTH`, `MENTHLTH`, `CVDINFR4`, `CVDCRHD4`, `CVDSTRK3`, `ASTHMA3`, `EXERANY2`, `_TOTINDA`, `SMOKE100`, `_SMOKER3`, `_RFSMOK3`, `WEIGHT2`, `HEIGHT3`, `WTKG3`, `HTIN4`, `HTM4`, `_BMI5`, `_BMI5CAT`, `_RFBMI5`, `_RFHLTH`, `DIABETE4`.
- Target `DIABETE4` counts, as counted in `data/BRFSS.csv` (the audit did not count them in `source/`): 3.0 288,996; 1.0 48,896; 4.0 8,470; 2.0 2,476; 7.0 495.
- Code meanings (from memory; check them against the BRFSS codebook): 1 = yes; 2 = yes, but only during pregnancy; 3 = no; 4 = no, pre-diabetes or borderline; 7 = don't know.
- Every column is float64, including the coded answers. By the audit's reading of `smote.py`, SMOTE buckets rows by their non-numeric columns and interpolates numeric ones, rounding only integer-typed columns. With no text columns, every SMOTE row would be an interpolation between two real rows, so a code would become fractional wherever the two rows differ (for example `GENHLTH` 2.37). This is an expectation, not measured; the profiler's SMOTE check measures it.

**Proposed values**
- First column: `SEXVAR`.
- Types: numeric for the measurements `PHYSHLTH`, `MENTHLTH`, `WEIGHT2`, `HEIGHT3`, `WTKG3`, `HTIN4`, `HTM4`, `_BMI5`; categorical for the coded answers (all other columns).
- `text_codes`: every categorical column except the target, so that SMOTE and the DPO pairs keep real codes, as they do on Adult.
- Target: binary, 1 versus {3, 4}, dropping 2 and 7, renamed through `target_classes` (for example 1 → "yes"; 3 and 4 → "no").
- `transaction_exclude`: keep one column per derived group (the generator table keeps them all, as vanilla would):
  - age: keep `_AGEG5YR`; exclude `_AGE_G`, `_AGE65YR`;
  - body size: keep `_BMI5CAT`; exclude `_BMI5`, `_RFBMI5`, `WEIGHT2`, `HEIGHT3`, `WTKG3`, `HTIN4`, `HTM4`;
  - general health: keep `GENHLTH`; exclude `_RFHLTH`;
  - smoking: keep `_SMOKER3`; exclude `SMOKE100`, `_RFSMOK3`;
  - exercise: keep `EXERANY2`; exclude `_TOTINDA`.

  That leaves 13 transaction columns: `SEXVAR`, `_AGEG5YR`, `GENHLTH`, `PHYSHLTH`, `MENTHLTH`, `CVDINFR4`, `CVDCRHD4`, `CVDSTRK3`, `ASTHMA3`, `EXERANY2`, `_SMOKER3`, `_BMI5CAT`, `DIABETE4`.
- Default split (the test split is about 69,000 rows).

**Open decisions**
1. Target: binary as proposed, keep 5 classes, or 3 classes (yes / no / pre-diabetes)?
2. Special codes (77/88/99-style) in the day and measurement columns: keep them as values (they become their own items), or map them to NA (those rows are then dropped)? In `PHYSHLTH` and `MENTHLTH`, 88 probably means "none" (from memory), which a value fix would map to 0.
3. `text_codes` for the coded columns: yes (proposed) or keep the floats as vanilla would read them? Decide with the SMOTE check.
4. Confirm the derived groups from the profiler output.

### 2.4 business_licenses: weak fit (optional)
**Facts**
- `source/business_licenses.csv`: 146,435 rows, 19 columns, with `licensestatus` in position 8.
- `data/business_licenses.csv`: 143,863 rows, with `SOURCE_LABEL`. That is 2,572 fewer rows, for an unknown reason.
- Target counts (in `data/`): Inactive 132,512; Closed 11,336; Revoked 14; Active 1.
- Columns: `council_district`, `zip`, `censustract`, `owneroccupied`, `addressed_license`, `licensetype`, `rentalcategory`, `numberofunits`, `legalentitytype`, `lat`, `lng`, `initialissuedate_year`, `mostrecentissuedate_year`, `expirationdate_year`, `inactivedate_year`, `license_duration_days`, `inactive_after_days`, `renewal_to_expiration_days`, `licensestatus`.

**Open decisions**
1. Which file to use, and why the row counts differ.
2. Target: binary Inactive versus Closed, dropping Revoked and Active?
3. Leakage: `inactivedate_year` and `inactive_after_days` probably encode the status. Drop them (`drop_columns`)? The profiler's leakage check gives evidence.
4. Location columns (`lat`/`lng`, `zip`, `censustract`, `council_district`) and the duration columns are derived from each other. Decide the exclusions from the profiler output.
5. Numeric-coded categories (`council_district`, `zip`, `censustract`): types and `text_codes`.

**Recommendation:** run only after diabetes_UCI and BRFSS.

### 2.5 university: contrast case (optional)
**Facts**
- `data/university.csv`: 15,107 rows, 20 columns including `SOURCE_LABEL` (dropped; the generic split replaces it). There is no source file.
- Columns: `semester`, `year`, `dept_name`, `credits`, `dept_building`, `budget`, `building`, `room_number`, `capacity`, `days`, `start_hr`, `start_min`, `end_hr`, `end_min`, `instructor_dept`, `instructor_salary`, `student_dept`, `grade`, `tot_cred`.
- Target: `tot_cred`, int64 with 130 distinct values (a regression target). Vanilla handles it: Type I pairs draw a numeric target from a different quantile bin when the column has more than 15 values (audit §4h).

**Expectation:** this is a joined database schema, so most rules will be exact functional dependencies (hard rules) with little soft structure. Gate 1 may fail; that outcome is itself a finding.

**Open decisions**
1. Keep the regression target (utility = R² and RMSE, S57), or choose a categorical target such as `grade`?
2. Numeric-coded categories (`year`, `room_number`, the hour and minute columns): types and `text_codes`.

### 2.6 wilt: pipeline check only
**Facts**
- `csv/example/wilt.csv` (tracked, from the public repo): 4,839 rows, 6 columns, no `SOURCE_LABEL`.
- 5 numeric features (`GLCM_Pan`, `Mean_G`, `Mean_R`, `Mean_NIR`, `SD_Plan`). Target `class`: "Diseased Tree" 4,578; "all other land cover" 261. The labels look swapped relative to UCI (from memory); this does not matter for a pipeline check.

**Use:** a CPU smoke test of the generic data, profiler and rule code (Prompt 3), not a study dataset. All features are numeric, so every item is a bin, and the test split (968 rows) is small. Card: `role: pipeline-check`, binary, positive class "all other land cover".

### 2.7 hotel: Hotel Booking Demand (study, added 2026-11-05)
- **Status:** CONFIRMED on 2026-11-05: the user asked to try new datasets ("try out these datasets, queue them in") and the recommended defaults were taken. Binding.
- **Source:** António, de Almeida and Nunes, Data in Brief 22 (2019), CC BY; the combined `hotels.csv` (TidyTuesday mirror, byte for byte). 119,390 rows, 4 with NA; target `is_canceled` written as `not_canceled` / `canceled` (44,220 cancelled).
- **Decisions:** drop `reservation_status(_date)` (they leak the target), `agent`, `company` (IDs), `country` (177 values), the date parts, `babies` and three rare counters; `previous_cancellations`, `required_car_parking_spaces`, `children` stay in the table but out of the rules. 20 columns.
- **Rules (ACTUAL rule mining):** target 165 / 222 / 144, held-out 132 / 97 / 89, Gate 1 PASS 268 / 329 / 234.

### 2.8 acs_income: ACS Income, the successor to Adult (study, added 2026-11-06)
- **Status:** CONFIRMED on 2026-11-06 (the user: "try out these datasets"; conversion, code maps, drops and target approved with "yes to both", 2026-11-05). Binding.
- **Source:** ACSIncome (Ding et al., NeurIPS 2021), 2018 ACS 1-year, all states, OpenML 43141, CC0. The ARFF is converted once by `configs/ar/datasets/sources/acs_income.py`, which writes every value as an integer and adds `income` = `>50K` when `PINCP` > 50,000 (the task's own target). 1,664,500 rows, no NA, 614,067 above $50K.
- **Decisions:** census codes written as words through `value_fixes` (2018 PUMS dictionary); drop `OCCP` (529 codes), `POBP` (224), `ST` (not one of the task's ten features) and `PINCP` (the target's source). 9 columns: `AGEP`, `COW`, `SCHL`, `MAR`, `RELP`, `WKHP`, `SEX`, `RAC1P`, `income`. Test split 332,900 rows.
- **Rules (ACTUAL rule mining):** target 34 / 20 / 21, held-out 10 / 20 / 14, Gate 1 PASS 37 / 36 / 31. Few rules because the table has only 8 features; no rule involves a "not applicable" code.

### 2.9 census_kdd: Census-Income KDD, adults only (study, added 2026-11-06)
- **Status:** CONFIRMED on 2026-11-06 (the user: "try out these datasets"; conversion and adults only approved with "yes to both", 2026-11-05). Column choices are the recommended defaults, taken as for hotel. Binding.
- **Source:** UCI 117 (1994-95 Current Population Surveys), CC BY 4.0. `configs/ar/datasets/sources/census_kdd.py` copies the lines with age >= 18 from `census-income.data` then `census-income.test` (inside `census.tar.gz` in UCI's zip) byte for byte into one headerless file. 215,574 rows, 18,566 above $50K (8.6%).
- **Decisions:** keep 13 columns plus `income` (`age`, `class_of_worker`, `education`, `marital_stat`, `major_industry_code`, `major_occupation_code`, `race`, `sex`, `full_or_part_time_employment_stat`, `tax_filer_stat`, `detailed_household_summary_in_household`, `citizenship`, `weeks_worked_in_year`); drop the instance weight and year, recodes of kept columns, columns that are 87-100% "Not in universe" or one value, the half-"?" migration columns, the three 43-value birth-country columns, `hispanic_origin` (88% one value; its literal "NA" would read as missing) and four mostly-zero money columns. Two values lose a trailing space (`value_fixes`).
- **Rules (ACTUAL rule mining):** target 163 / 167 / 288, held-out 217 / 173 / 91, Gate 1 PASS 397 / 373 / 382. 17-22% of target and held-out rules involve "Not in universe" (Bank: 21-24%, Adult: 0-2%).

### 2.10 mushroom: UCI Mushroom (study, CONFIRMED 2026-11-07)
- **Status:** drafted 2026-10-28 (`status.md` §2.26); CONFIRMED on 2026-11-07 when the user asked for two more datasets ("can we start the run for two new most suitable datasets"). The two open decisions were taken as recommended. Binding.
- **Source:** UCI 73 (Schlimmer 1981), CC BY 4.0, `agaricus-lepiota.data` from UCI's zip. 8,124 rows, 22 categorical features, target `class` (`edible` 4,208 / `poisonous` 3,916).
- **Decisions:** every one-letter code written as its word from `agaricus-lepiota.names` (`bruises` t/f as yes/no); `stalk-root` dropped (its 2,480 "?" would remove 31% of the rows). Test split 1,625 rows.
- **Rules (ACTUAL rule mining):** target 952 / 861 / 988, held-out 748 / 816 / 729, Gate 1 PASS 1,936 / 1,974 / 2,066.

### 2.11 hotel_n6000, acs_income_n6000, census_kdd_n6000: the 6,000-row arms (2026-11-07)
- **Status:** CONFIRMED on 2026-11-07 by the user ("we need the results for all the datasets ... 1000 + Smote / 6000 for all 6"). Binding.
- **Values:** each is its base card with three changes, as for adult_n6000 and bank_n6000: `name: <d>_n6000`, `split.n_train: 6000`, `split.n_aug: 0`. Same source, cleaning, columns, types, drops and expected counts; each `test.csv` is byte-identical to its base dataset's.
- **Rules (ACTUAL rule mining, 2026-11-07), target / held-out, Gate 1:**
  - hotel_n6000: 359 / 394, 400 / 389, 536 / 266; PASS 663 / 680 / 703.
  - acs_income_n6000: 86 / 18, 59 / 43, 92 / 21; PASS 90 / 97 / 93.
  - census_kdd_n6000: 241 / 501, 476 / 261, 473 / 219; PASS 782 / 762 / 727.
  All under `results/ar/<d>_n6000/rules/`.
- mushroom has no 6,000-row arm: it is replaced by credit_default (status.md §7, 2026-11-07).

### 2.12 credit_default and credit_default_n6000: Default of Credit Card Clients (replaces mushroom, 2026-11-07)
- **Status:** CONFIRMED on 2026-11-07. The user chose it to replace mushroom ("Replace with Credit Default"); the column choices are the recommended defaults, taken as for hotel. Binding.
- **Source:** UCI id 350 (Yeh and Lien 2009), via the OpenML copy id 42477 (CC0, md5 as OpenML lists it), because UCI's file is .xls. Converted once by `configs/ar/datasets/sources/credit_default.py`, which renames the columns to UCI's names and writes integers. CSV sha256 `84ba892a...0248`.
- **Values:**
  - 30,000 rows, no missing values; target `default_next_month`, "yes" 6,636 / "no" 23,364.
  - Codes are written as words. For the repayment status, -2 and 0 are not in UCI's documentation and are read as "No-consumption" and "Revolving".
  - Dropped: ID and the 12 bill and payment amounts. Kept: 12 columns (credit limit, sex, education, marriage, age, six repayment-status columns, the target).
  - credit_default_n6000 is the same card with `n_train: 6000, n_aug: 0`; the two arms have byte-identical test splits.
- **Rules (ACTUAL rule mining, 2026-11-07), target / held-out, Gate 1:**
  - credit_default: 471 / 189, 294 / 494, 455 / 227; PASS 723 / 783 / 745.
  - credit_default_n6000: 515 / 276, 473 / 349, 375 / 377; PASS 759 / 794 / 767.

## 3. Datasets chosen for this build

Decided by the user on 2026-10-11 (Prompt 1; `status.md` §6 Q10, §7). Order:
1. **adult** — the reference dataset, through Gate 2 and Phase 2. Card values already confirmed (§2.1); card file written in Prompt 2.
2. **diabetes_UCI** — study dataset. DRAFT card and profile in Prompt 3; its open decisions (§2.2) settled there with profiler evidence, then CONFIRMED.
3. **BRFSS** — study dataset. Same route in Prompt 3; its four open decisions (§2.3) need the profiler's Part A special-code evidence and the SMOTE check.
4. **wilt** — **pipeline check only** (`role: pipeline-check`, DRAFT card). A CPU smoke test of the generic data, profiler and rule code. Never a study result, and it gets no prereg tag.

`business_licenses` and `university` are **not** in this build. They stay optional and would be added later through Prompt 7 (roadmap BD).

Phase 2 runs for every chosen study dataset whose Gate 2 says GO.

## 4. A dataset not listed here
Put its CSV at `datasets/<name>/source/<name>.csv` (git-ignored, like the others) and run Prompt 7 with that name (or list it in Prompt 1, before the build), naming the target column. Claude Code drafts the card from the profiler, adds a section here, and asks about every field. It works if the data is one table with one target column (binary, multiclass or numeric), has well over 1,000 rows, and a serialized row fits GPT-2's 1,024-token context (S46). Dates, free text and ID columns need a decision (usually `drop_columns`); a need for a new card field is a stop-and-ask.
