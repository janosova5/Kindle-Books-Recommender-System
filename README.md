# Kindle Book Recommender

**▶ Open the app: https://kindle-books-recommender-system.streamlit.app**

A recommender of Kindle books built on the public **Amazon Reviews'23**
data (Kindle Store, 5-core). It is a school project for the course
*Modelling in Data Science* (4EK481/4EK666). The repository contains the
notebooks that prepare the data, train, tune and test the models, the
Streamlit app that serves them, and all project reports in
[`reports/`](reports/).

## Contents

- [Reports](#reports)
- [Installation](#installation)
- [Notebooks: order and what they do](#notebooks-order-and-what-they-do)
- [Quick and full reproduction (`RETRAIN`)](#quick-and-full-reproduction-retrain)
- [Reproducibility](#reproducibility)
- [Viewing the results without running anything](#viewing-the-results-without-running-anything)
- [Where to find the numbers of each report](#where-to-find-the-numbers-of-each-report)
- [The app](#the-app)
- [Repository structure](#repository-structure)

## Reports

| Report | File |
|---|---|
| Problem Definition – Data | [`reports/1_Problem_Definition_Data_Janosova.pdf`](reports/1_Problem_Definition_Data_Janosova.pdf) |
| Problem Definition – Questions | [`reports/2_Problem_Definition_Questions_Janosova.pdf`](reports/2_Problem_Definition_Questions_Janosova.pdf) |
| Model Development Report | [`reports/3_Model_Development_Report_Janosova.docx`](reports/3_Model_Development_Report_Janosova.docx) |
| Model Assurance Report | [`reports/4_Model_Assurance_Report_Janosova.docx`](reports/4_Model_Assurance_Report_Janosova.docx) |

## Installation

Python **3.11** (the results were produced with 3.11.18).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-notebooks.txt   # notebooks + app
# or only the app:
pip install -r requirements.txt
```

`requirements.txt` contains only what the app needs (it is also used by
Streamlit Community Cloud). `requirements-notebooks.txt` adds the libraries
for the notebooks (`implicit`, `duckdb`, `matplotlib`, Jupyter). All versions
are pinned to the ones used for the results: numpy 2.4.6, pandas 3.1.1,
scipy 1.17.1, pyarrow 25.0.1, implicit 0.7.3, duckdb 2.0.0.

Hardware: the notebooks were run on a MacBook with 18 GB RAM (DuckDB is limited to 8 GB). About **25 GB of
free disk space** is needed for the raw data and the derived files.

## Notebooks: order and what they do

Start Jupyter in the repository and run the notebooks **from the `notebooks/`
folder** (all paths are relative, e.g. `../data`). Run them in the order
**01 → 02 → 03 → 04**.

| Notebook | What it does | Creates | Needed by | Run time (approx.) |
|---|---|---|---|---|
| [`01_data_preparation`](notebooks/01_data_preparation.ipynb) | Downloads the raw Amazon Reviews'23 Kindle files (about 15 GB) and builds the clean tables with DuckDB. | `data/interactions.parquet`, `data/books.parquet` (+ the raw files in `data/`) | 02, 03, 04 | download: depends on the connection (tens of minutes); processing: about 2 minutes |
| [`02_training`](notebooks/02_training.ipynb) | Time split (training before July 2022, validation July–December 2022), 30,000-book catalogue, tuning of Popularity, ItemKNN, EASE, ALS and BPR, stability check on a second period, export of the models for the app, `recommender.py` and its tests. | `artifacts/results/*.json`, `cache/main_split.pkl`, `figures/validation_curves.png`, `figures/als_loss.png`, `figures/catalogue_coverage.csv`, app files in `artifacts/` (only if missing) | 04, app | `RETRAIN = False`: a few minutes (first run builds the split); `RETRAIN = True`: many hours (see below) |
| [`03_inference`](notebooks/03_inference.ipynb) | Inferential question: yearly share of ratings that go to the top 1 % of books (2011–2022), all visible reviews, 95 % Poisson bootstrap over users. | `data/raw_reviews_slim.parquet`, `figures/inference_top1_share.png/.csv` | 04 (raw vs 5-core check) | a few minutes the first time, then about 1–2 minutes |
| [`04_assurance`](notebooks/04_assurance.ipynb) | Backtest of the **frozen** app models on January–September 2023 (first time the test period is used): test plan, results per month and segment, paired bootstrap ALS vs ItemKNN, sense checks, test register, uncertainty and stress. | `artifacts/assurance/*`, `figures/assure_*.png` | – | about 5 minutes |

Notes:

- The trained models used by the app (`artifacts/catalog.parquet`,
  `itemknn_sim.npz`, `als_item_factors.npy`, `popularity.json`,
  `model_params.json`) are **already in the repository**, because the app
  needs them. Notebook 04 therefore tests exactly the files the app uses and
  needs only the data from notebook 01 and the validation results from
  notebook 02 (`artifacts/results/`).
- Section 10 of notebook 02 writes `recommender.py` and
  `tests/test_recommender.py` with `%%writefile`. The versions in the
  repository are the same code (the test file differs only in variable names).
- `scripts/` belongs to the **Problem Definition Report** (an earlier,
  separate workflow). The three scripts are run in this order, from the
  folder with the data (e.g. `%run kindle_download.py` in a notebook):
  1. `kindle_download.py`: downloads the three Amazon Reviews'23 files
     (5-core ratings, book metadata, raw reviews), checks that they are
     complete and resumes an interrupted download;
  2. `kindle_eda.py`: exploratory statistics and the two figures for the
     Problem Definition Report;
  3. `kindle_filter_to_parquet.py`: reduces the raw files to the 5-core
     subset.

  Notebooks 01–04 are a self-contained workflow (notebook 01 downloads the
  data itself). **To reproduce only the notebooks, the scripts are not
  needed.** The scripts were translated to English after the report was
  submitted (comments, printed text and figure labels only, the code is the
  same), so figures made with the original version may have Slovak labels.

## Quick and full reproduction (`RETRAIN`)

Tuning all models takes many hours (35 ALS settings up to 1,024 factors,
EASE needs the inverse of a 30,000 × 30,000 matrix for every λ, which took
1.5–25 minutes each, BPR runs 100 epochs per setting). Notebook 02 therefore
has a switch in cell 0:

- **`RETRAIN = False` (default, quick):** the tuning results are **not
  recomputed**. The second cell runs
  [`import_previous_results.py`](import_previous_results.py), which writes the
  results of my original full run to `artifacts/results/`. **These values were
  copied from the printed outputs of that run** (some rounded to 4 decimals);
  each section then only loads them and prints the tables and figures. The
  model export for the app is also skipped, because the files already exist.
- **`RETRAIN = True` (full):** every section recomputes its results from
  `data/interactions.parquet` and overwrites `artifacts/results/` (and, in
  section 9, the app's model files). This takes many hours.

The notebook 02 in this repository was run top to bottom with
`RETRAIN = False` (Restart Kernel & Run All), so its tables show the imported
results of the original run, not a new computation.

## Reproducibility

- `SEED = 42` is used everywhere (numpy, ALS, BPR, bootstraps, samples).
- The time cut-offs are fixed in the notebooks: training before 1 July 2022,
  validation July–December 2022, app models trained on all ratings before
  1 January 2023, test January–September 2023.
- With other library versions (especially `implicit`, numpy and BLAS) the
  numbers can differ slightly. The ranking of the models should not change.
- `pytest -q` checks that `recommender.py` (and therefore the app) returns
  exactly the top-10 lists computed in notebook 02
  (`artifacts/expected_outputs.json`).

## Viewing the results without running anything

- Open the `.ipynb` files in [`notebooks/`](notebooks/) directly on GitHub:
  they are saved **with all outputs**.
- Or download the same notebooks as HTML from [`html/`](html/) and open them
  in a browser (useful if GitHub fails to render a large notebook).
- All figures used in the reports are in [`figures/`](figures/).

To regenerate the HTML files:

```bash
jupyter nbconvert --to html notebooks/*.ipynb --output-dir html
```

## Where to find the numbers of each report

| Report / part | Notebook and section |
|---|---|
| **Problem Definition – Data** (size, sparsity, missing values, rating distribution) | `scripts/kindle_download.py` → `scripts/kindle_eda.py`; the cleaned counts are re-checked in notebook 01, sections 2 and 3 |
| **Problem Definition – Questions** | conceptual report; the questions are answered in the reports below |
| **Model Development, Part I** (candidates and assumptions) | notebook 02, sections 2–6 (one section per model) |
| **Model Development, Part II – Criteria** (ALS vs BPR) | notebook 02, sections 5 (ALS) and 6 (BPR) |
| **Model Development, Part II – Tuning** (validation design, coverage, results table, earlier period) | notebook 02, sections 1 (split, catalogue coverage), 2–6 (grids), 7 (summary, `validation_curves.png`), 8 (stability check) |
| **Model Development, Part II – Optimizer** (EASE residual, ALS convergence and seeds, export) | notebook 02, sections 4, 5 ("convergence and sensitivity to the seed", `als_loss.png`) and 9 |
| **Model Development, Part II – Inference** (top 1 % share, bootstrap CIs) | notebook 03 (`inference_top1_share.png/.csv`) |
| **Model Development, Part III – Production** (app tests, sanity checks) | notebook 02, sections 10–11; `tests/`; the app |
| **Model Assurance, Part I – Backtesting**: test plan | notebook 04, section 1 |
| ↳ backtest design, test data, raw vs 5-core volume | notebook 04, sections 2–3 |
| ↳ results overall / per month / per segment | notebook 04, section 4 (`assure_monthly.png`) |
| ↳ is the difference real? (paired bootstrap) | notebook 04, section 5 |
| ↳ does the champion make sense? (position, errors, directional check) | notebook 04, section 6 (`assure_position.png`) |
| ↳ inference and decision questions | notebook 04, section 2 (raw vs 5-core) and notebook 03 |
| ↳ test register and decision | notebook 04, section 7 |
| **Model Assurance, Part II – Uncertainty** | notebook 04, "Part II – Uncertainty" (+ CIs in section 4) |
| **Model Assurance, Part III – Stress** (data range, drift/PSI, coverage) | notebook 04, "Part III – Stress" (`assure_history.png`) |

## The app

1. Select 1–10 books you like. You can search by title or author.
2. Click **Confirm selection**.
3. Choose a model, or switch on **Compare all models at once**.
4. Click **Get recommendations** to see **10 recommended books**.

| Model | What it recommends |
|---|---|
| **Popularity** | The most popular books, without personalisation |
| **ItemKNN** | Books similar to the ones you selected (item–item similarity, k = 100) |
| **ALS** | Personalised recommendations from latent factors (1024 factors, λ = 1, α = 200) |

If a model cannot score your selection, the app shows popular books instead
and says so in a short note. The models are trained on ratings given
**before 2023**; the catalogue contains the **30,000 books with the most
ratings in the last 12 months of the training period**.

Run it locally:

```bash
pip install -r requirements.txt
streamlit run app.py        # then open http://localhost:8501
pytest -q                   # tests
```

The live app is hosted on Streamlit Community Cloud and redeploys
automatically after each push to `main`.

## Repository structure

```
├── README.md
├── requirements.txt             app dependencies (pinned)
├── requirements-notebooks.txt   + notebook dependencies (pinned)
├── notebooks/                   01–04, saved with outputs
├── html/                        the same notebooks as HTML
├── import_previous_results.py   writes the original tuning results (RETRAIN = False)
├── scripts/                     download, EDA and filter scripts for the Problem Definition report
├── figures/                     figures and small tables used in the reports
├── reports/                     all reports
├── app.py, app_service.py       Streamlit app
├── recommender.py               computes the recommendations (used by the app and notebook 04)
├── artifacts/                   trained models used by the app
└── tests/                       pytest tests of the app and recommender
```

Not in the repository (created by the notebooks): `data/` (raw and derived
data, several GB), `cache/`, `artifacts/results/` and `artifacts/assurance/`.

Data source: [Amazon Reviews'23](https://amazon-reviews-2023.github.io)
(Hou et al., 2024). The repository contains no raw reviews.
