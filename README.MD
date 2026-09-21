# ReTabSyn — FD branch

Synthetic tabular data generation with [GReaT](https://github.com/kathrinse/be_great):
a GPT-2 model is fine-tuned on a table's rows, then generates new rows that look
like them. This branch (`exp/fd`) adds functional-dependency (FD) aware
evaluation and fine-tuning on top of the original ReTabSyn code.

This README covers **training a model and generating synthetic data**.

## Contents

1. [Setup](#1-setup)
2. [Running on your own account or machine](#2-running-on-your-own-account-or-machine)
3. [How the repo is organised](#3-how-the-repo-is-organised)
4. [Prepare a dataset](#4-prepare-a-dataset)
5. [Train and generate](#5-train-and-generate)
6. [Generate at another temperature](#6-generate-at-another-temperature)
7. [Settings you will change](#7-settings-you-will-change)
8. [Adding a new dataset](#8-adding-a-new-dataset)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Setup

### Get the code

```bash
git clone git@github.com:AtharvaLohare/ReTabSyn.git
cd ReTabSyn
git checkout exp/fd
```

### Create the conda environment

The scripts activate an environment named **`retabsyn`**, but `environment.yml`
is named `rluf`. Pass `-n` so the name matches:

```bash
conda env create -f environment.yml -n retabsyn
```

### Before you run anything

The scripts contain paths for the account that wrote them. **Unless you are that
account, you have to change some of them first** — see
[section 2](#2-running-on-your-own-account-or-machine). This applies even if you
are on the same cluster.

---

## 2. Running on your own account or machine

A few settings are hardcoded. Some are tied to **one user's account**, and some to
**the IITH GPU cluster**. Which ones you change depends on where you are running.

### What to change

| file | line | setting | another user, same cluster | a different machine |
|---|---|---|---|---|
| `scripts/_env.sh` | 7 | `export HOME=/u/student/2023/es23btech11010` | **change** | **change** |
| `scripts/_env.sh` | 8 | `source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh` | keep | **change** |
| `slurm/job.sbatch` | 3 | `#SBATCH --partition=cse-ai-gpu-all` | keep | **change** |
| `slurm/job.sbatch` | 14 | `#SBATCH --output=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.out` | **change** | **change** |
| `slurm/job.sbatch` | 15 | `#SBATCH --error=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.err` | **change** | **change** |
| `slurm/job.sbatch` | 27 | `cd /u/student/2023/es23btech11010/ReTabSyn` | **change** | **change** |

Line numbers can drift as the files change, so search for the text if they
don't match.

- **`HOME`** must be *your* home directory. Conda looks there for the
  `retabsyn` environment you created, so with someone else's path it activates
  the wrong environment, or fails.
- **`--output`, `--error` and `cd`** must point at *your* copy of the repo. With
  someone else's path, the job either can't write its logs or runs their code.
- **`conda.sh` and `--partition`** are shared by everyone on the IITH cluster, so
  only change them on a different machine.

`slurm/real_baseline.sbatch` has the same partition, output, error and `cd`
lines. Change it too if you use it.

### Finding your values

```bash
echo $HOME          # your home directory
pwd                 # run inside the repo: this is the path for --output, --error and cd
conda info --base   # conda.sh is at <this path>/etc/profile.d/conda.sh
sinfo               # lists your cluster's partitions; pick one with GPUs
```

### Check it works

```bash
source scripts/_env.sh
```

On a GPU node this should print `CUDA available: True`. If it prints `False`, or
can't find the environment, recheck the `HOME` and `conda.sh` lines.

### What you need

- **An NVIDIA GPU with CUDA.** Training uses mixed precision (fp16), which needs
  a GPU, so it will not run on a CPU. Everything here was tested on a 32 GB V100.
- **Conda**, with the `retabsyn` environment from [Setup](#1-setup).
- **SLURM is optional** — see below.

### Without SLURM

On a machine with a GPU but no SLURM, skip `slurm/job.sbatch` and run the script
directly:

```bash
bash scripts/pretrain.sh BRFSS
```

Then only the two `scripts/_env.sh` lines matter. A BRFSS run takes about 8 hours,
so start it inside `tmux` or with `nohup` — otherwise it stops when you
disconnect:

```bash
nohup bash scripts/pretrain.sh BRFSS > pretrain_BRFSS.log 2>&1 &
```

### Getting the data

Not every dataset's raw data is in the repository:

| dataset | raw data |
|---|---|
| `university`, `wilt` | included — nothing to do |
| `adult` | downloaded automatically by `prepare.py` |
| `BRFSS`, `diabetes_UCI`, `business_licenses` | **not included** — get the CSV and put it in `datasets/<name>/source/` |

The large CSVs are kept out of git on purpose. Their train/test split files and
config *are* included, so once the CSV is in place, `prepare.py` runs as normal.

**Use the same version of the CSV.** BRFSS and diabetes_UCI ship split files
that match an exact row count. With a different version of the data,
`prepare.py` stops with an error about the row count, rather than applying the
wrong split.

---

## 3. How the repo is organised

Each dataset lives in its own folder, and each run writes to its own folder:

```
datasets/<name>/
    source/          raw data you supply, plus any shipped split indices
    data/            prepared data the model trains on   (written by prepare.py)
    dataset.yaml     every setting for this dataset
    prepare.py       turns source/ into data/
    fd_stats.json    FD lookup tables                    (written by prepare.py)

runs/<name>/pretrain/
    model/           the trained model
    model_great/     the same model in GReaT's format
    sample.csv       the synthetic data                  ← the output
```

Datasets available: `BRFSS`, `diabetes_UCI`, `university`, `business_licenses`,
`adult`, `wilt`.

`dataset.yaml` is the single source of truth. Nothing about a dataset is set on
the command line.

---

## 4. Prepare a dataset

Run once per dataset, and again whenever its source data changes:

```bash
source scripts/_env.sh
python datasets/BRFSS/prepare.py
```

It reads `source/`, marks each row as `train` or `test`, and writes
`data/BRFSS.csv`. Expected output:

```
Read datasets/BRFSS/source/BRFSS.csv: (349333, 26)
Wrote datasets/BRFSS/data/BRFSS.csv: 349333 rows (314399 train / 34934 test)
Wrote datasets/BRFSS/fd_stats.json
```

**The train/test split.** If the dataset ships `train_indices.npy` and
`test_indices.npy` in `source/`, those are used exactly. This matters when
comparing against other generators: they were trained on that split, so a
different one would leak their test rows into our training data. BRFSS and
diabetes_UCI both ship one. Other datasets get a seeded random split.

`adult` downloads its data instead of reading `source/`.

---

## 5. Train and generate

**Training and generation are one job.** It trains GPT-2 on the table, then
immediately generates the synthetic data.

### On the cluster (SLURM)

```bash
sbatch --job-name=pretrain_BRFSS slurm/job.sbatch pretrain BRFSS
```

The job runs on `cse-ai-gpu-all` with one GPU and a 24-hour limit.

### Directly on a GPU node

```bash
bash scripts/pretrain.sh BRFSS
```

### Watching it

```bash
squeue -u $USER                                            # is it running?
tail -f slurm/pretrain_BRFSS_<jobid>.out                   # which stage
tr '\r' '\n' < slurm/pretrain_BRFSS_<jobid>.err | tail -1  # progress bar
```

The log prints `Fitting!` when training starts, and
`Saved synthetic data to runs/BRFSS/pretrain/sample.csv` when it is done.

### Output

```
runs/BRFSS/pretrain/sample.csv     ← synthetic data
runs/BRFSS/pretrain/model/         ← trained model
```

### How long it takes

Measured on one V100, running alone:

| dataset | train rows | epochs | training | generation | total |
|---|---|---|---|---|---|
| diabetes_UCI | 90,990 | 10 | 2h 32m | 1h 20m | **3h 52m** |
| BRFSS | 314,399 | 5 | 4h 01m | 4h 10m | **8h 11m** |

Generation runs at roughly 21–23 rows per second, so for large datasets it
takes about as long as training.

### Running several datasets

Submitting two at once can run out of GPU memory at startup. Chain them instead,
so the second waits for the first:

```bash
A=$(sbatch --parsable --job-name=pretrain_diabetes_UCI slurm/job.sbatch pretrain diabetes_UCI)
sbatch --dependency=afterany:$A --job-name=pretrain_BRFSS slurm/job.sbatch pretrain BRFSS
```

---

## 6. Generate at another temperature

Temperature controls how adventurous the model is. The default is **0.7**.

- **Lower** — safer. The model favours common values, so rare categories come out
  under-represented. At 0.7, BRFSS's rarer diabetes classes appear at about half
  their real frequency.
- **Higher** — more varied and closer to the real mix of rare values, but more
  rows come out malformed.

Once a model is trained, you can generate at a new temperature **without
retraining**:

```bash
sbatch --export=ALL,OVERWRITE=1,TEMPERATURE=0.8 --job-name=gen_BRFSS_08 \
       slurm/job.sbatch pretrain BRFSS
```

This loads the saved model, skips training, and writes a separate file:

```
runs/BRFSS/pretrain/sample.csv          ← temperature 0.7 (unchanged)
runs/BRFSS/pretrain/sample_T0.8.csv     ← temperature 0.8 (new)
```

It takes only the generation time: about 4h 10m for BRFSS and 1h 20m for
diabetes_UCI.

> **Always set `TEMPERATURE` when using `OVERWRITE=1`.** Without it, the
> temperature defaults to 0.7 and **replaces your existing `sample.csv`** with a
> fresh draw from the same model.

To use a different temperature permanently, set it in `dataset.yaml` instead
(see below).

---

## 7. Settings you will change

All in `datasets/<name>/dataset.yaml`:

```yaml
outputs:
  primary: BRFSS.csv        # which prepared file to train on
  subsample_size: null      # set a number to train on a random subset instead

split:
  indices_dir: source       # use the shipped train/test split, if there is one

train:
  epochs: 5                 # passes over the training data
  batch_size: 32
  n_synth: 349333           # how many synthetic rows to generate
  temperature: 0.7          # optional; defaults to 0.7
```

**`n_synth`** — how many rows to generate. Left unset, it generates one row per
*training* row. To compare against other generators, set it to the **full**
dataset size (train + test), since that is what they produce. This does not show
the model any test data; it only sets how many new rows to invent.

**`epochs`** — larger datasets need fewer. BRFSS uses 5 and diabetes_UCI uses 10.

After changing anything under `split` or `outputs`, run `prepare.py` again.

---

## 8. Adding a new dataset

1. Create the folder and copy **only** the config and the prepare script:
   ```bash
   mkdir -p datasets/<new_name>/source
   cp datasets/diabetes_UCI/dataset.yaml datasets/diabetes_UCI/prepare.py datasets/<new_name>/
   ```
   Don't copy the whole folder. That would bring diabetes_UCI's data and its
   split indices along, and `prepare.py` would then try to apply diabetes's
   train/test split to your data.
2. Put your CSV in `datasets/<new_name>/source/`. If it comes with a split, add
   its `train_indices.npy` and `test_indices.npy` there too.
3. Edit `dataset.yaml` — at least `name`, `source.path`, `target`,
   `outputs.primary`, `train.n_synth` and `train.epochs`.
   - **No shipped split?** Delete the `indices_dir: source` line, so a seeded
     random split is used instead.
   - **No FDs to declare?** Set `fds: []`.
4. In `prepare.py`, change `NAME = "diabetes_UCI"` to the new name.
5. Prepare, then train:
   ```bash
   python datasets/<new_name>/prepare.py
   sbatch --job-name=pretrain_<new_name> slurm/job.sbatch pretrain <new_name>
   ```

---

## 9. Troubleshooting

**`Error: runs/<name>/pretrain already contains a pretrained model.`**
A model is already saved there. This protects you from retraining by accident.
- To **retrain from scratch**, delete the run folder first:
  `rm -rf runs/<name>`
- To **generate at a new temperature** from the saved model, see
  [section 6](#6-generate-at-another-temperature).

**`torch.OutOfMemoryError: CUDA out of memory`**
Another job is holding the GPU. Chain your jobs with `--dependency=afterany:<jobid>`
rather than submitting them together.

**`Error: datasets/<name>/data/<name>.csv not found`**
Run `python datasets/<name>/prepare.py` first.

**The job was killed for running out of time.**
The limit is 24 hours in `slurm/job.sbatch`. BRFSS needs about 8, so this
should only affect much larger datasets.

**The synthetic file is smaller than I expected.**
File managers measure in MiB (1,048,576 bytes), so a 41.7 MB file shows as
about 39.8. Check the row count instead:
`wc -l runs/<name>/pretrain/sample.csv`.

---

