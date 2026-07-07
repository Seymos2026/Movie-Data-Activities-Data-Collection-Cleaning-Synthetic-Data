# Movie Data Activities — Data Collection, Cleaning & Synthetic Data

**Group:** Overfitters
**Members:** Ahmed Seyam · Mustafa Soyhan

Two hands-on data activities exploring the full lifecycle of preparing data for analysis — first with a **real** dataset (IMDb), then with **LLM-generated synthetic** data. The focus throughout is data collection, cleaning, validation, preparation, and exploratory visualization. **No mining, prediction, classification, clustering, or recommender algorithms are used** — this is deliberately about the groundwork that comes *before* modelling.

> Core lessons: *before we mine data, we must understand it*, and *generating data is easy — generating useful, valid, and responsible data is hard.*

---

## Interactive dashboard

A single self-contained HTML dashboard summarises both activities with interactive charts (built with Chart.js). No server or install needed.

**[`dashboard/index.html`](dashboard/index.html)** — open in any browser (double-click). Use the switcher at the top to move between Activity 1 and Activity 2.

Tabs:

- **Activity 1 (IMDb):** Clean data · Clear assumptions · Proper preprocessing · Basic exploratory analysis · Visual understanding
- **Activity 2 (Synthetic):** Schema & constraints · Prompt & generation · Validation · Cleaning · Visual understanding

---

## Repository structure

```
.
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── dashboard/
│   └── index.html                      # interactive dashboard (both activities)
├── activity1_imdb/                      # Activity 1 — real IMDb data
│   ├── README.md
│   ├── notebook/Activity1_IMDb.ipynb    # runnable: download → clean → merge → visualize
│   ├── report/Activity1_IMDb_Report.docx
│   ├── data/imdb_clean.csv              # cleaned analysis table (40,010 movies)
│   └── figures/                         # exported charts
└── activity2_synthetic/                 # Activity 2 — LLM synthetic data
    ├── README.md
    ├── notebook/Activity2_Synthetic.ipynb
    ├── report/Activity2_Synthetic_Report.docx
    ├── scripts/generate_synthetic_data.py
    ├── data/
    │   ├── movies_synthetic_raw.csv      # raw LLM output (with flaws)
    │   └── movies_synthetic_clean.csv    # validated & cleaned (90 movies)
    └── figures/
```

---

## Activity 1 — AI-Assisted Data Collection & Preparation (IMDb)

Uses the official **IMDb non-commercial datasets** (`title.basics` + `title.ratings`). The notebook downloads the data, decodes IMDb's `\N` missing marker, converts types, filters to movies (1980–2026, non-adult, sane runtimes), merges the two tables on `tconst`, keeps films with **≥ 1000 votes**, and engineers `decade`, `mainGenre`, and `runtimeCategory`.

**Result:** a clean table of **40,010 movies with zero missing values**, plus four exploratory charts (movies by decade, rating distribution, votes-vs-rating, rating by genre).

See [`activity1_imdb/README.md`](activity1_imdb/README.md) for details.

## Activity 2 — Creating Synthetic Data Using LLMs

An LLM was prompted to generate 100 fictional movies as CSV. As is typical, the output *looked* clean but broke several of its own constraints. Validation caught **15 categories of problems** (out-of-range years/ratings, oversized runtime, negative budget, duplicate ID/title, missing cells, numbers stored as text like `12,500` and `120 min`, and inconsistent genre labels like `SciFi`/`Science Fiction`). Cleaning repaired the fixable formatting and removed unfixable rows, leaving **90 valid movies** that pass every rule.

See [`activity2_synthetic/README.md`](activity2_synthetic/README.md) for details.

---

## How to run

Requires Python 3.9+.

```bash
# 1. install dependencies
pip install -r requirements.txt

# 2. Activity 1 — the notebook downloads the IMDb data itself (~250 MB) on first run
jupyter notebook activity1_imdb/notebook/Activity1_IMDb.ipynb

# 3. Activity 2 — regenerate the synthetic data + charts, or just open the notebook
python activity2_synthetic/scripts/generate_synthetic_data.py
jupyter notebook activity2_synthetic/notebook/Activity2_Synthetic.ipynb

# 4. dashboard — just open in a browser
open dashboard/index.html
```

---

## Publishing to GitHub

From the repository folder:

```bash
git init
git add -A
git commit -m "Initial commit: Activities 1 & 2 — data prep, synthetic data, dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/Overfitters-movie-data-activities.git
git push -u origin main
```

(Or use GitHub Desktop / the `gh` CLI: `gh repo create Overfitters-movie-data-activities --public --source=. --push`.)

---

## Data sources & notes

- Activity 1 data: [IMDb non-commercial datasets](https://datasets.imdbws.com/) ([documentation](https://developer.imdb.com/non-commercial-datasets/)), for personal and non-commercial use. Raw `.tsv.gz` files are **not** committed (see `.gitignore`); the notebook downloads them on demand.
- Activity 2 data is entirely **fictional and synthetic** — titles and values do not correspond to real films.
- All analysis is exploratory and descriptive; no predictive or clustering models are used.
