# Activity 2 — Creating Synthetic Data Using LLMs

**Group:** Overfitters · **Members:** Ahmed Seyam, Mustafa Soyhan

Use an LLM to generate a synthetic movie dataset, then inspect, validate, clean, and visualize it. Data quality and visualization only — no mining, prediction, or clustering.

## The idea

LLM output *looks* clean but hides mistakes. The point of this activity is to define a schema and constraints up front, then **catch and fix** the errors the model makes.

## Schema

`movie_id, title, release_year, genre, runtime_minutes, country, average_rating, num_votes, budget_million, revenue_million, content_rating`

Constraints: `release_year` 1980–2026 · `runtime_minutes` 60–240 · `average_rating` 1.0–10.0 · `num_votes` positive · `budget_million`/`revenue_million` ≥ 0 · `genre` from a fixed list of 12 · no missing values · unique `movie_id`.

## The prompt

> Create a synthetic dataset of 100 fictional movies in CSV format. Include the columns: movie_id, title, release_year, genre, runtime_minutes, country, average_rating, num_votes, budget_million, revenue_million, and content_rating. Use only fictional movie titles. Use release years between 1980 and 2026. Use runtime values between 60 and 240 minutes. Use average ratings between 1.0 and 10.0. Use realistic but fictional values. Do not include explanations. Return only the CSV table.

## What validation caught (15 categories)

Out-of-range years (`M016`, `M089`) and ratings (`M008`, `M023`), oversized runtime (`M034`), negative budget (`M049`), duplicate `movie_id` (`M015`) and duplicate title, missing cells, numbers stored as text (`12,500`, `120 min`, `N/A`), and inconsistent genre labels (`SciFi`, `Science Fiction`, `comedy`).

## Cleaning policy

Repair fixable **formatting** (strip commas/units, standardise genre labels); **remove** rows that violate a hard constraint rather than invent a value we cannot know; drop rows with missing required values.

**Result:** 100 raw rows → **90 clean rows** that pass every validation rule (asserted in the notebook).

## Files

- `data/movies_synthetic_raw.csv` — raw LLM output (with flaws)
- `data/movies_synthetic_clean.csv` — validated & cleaned
- `scripts/generate_synthetic_data.py` — reproduces the raw dataset, runs validation + cleaning, and exports figures
- `figures/` — genre bar, rating histogram, runtime histogram, budget-vs-revenue scatter

## Limitation

Even after cleaning, the data is **too smooth to be realistic** — ratings/runtimes cluster near the middle, and the budget–revenue relationship is a plausible pattern the model *invented*, not observed. Useful for prototyping and practising validation; not evidence about the real world, and not suitable for training a real model.

## Run

```bash
pip install -r ../requirements.txt
python scripts/generate_synthetic_data.py     # regenerate data + figures
jupyter notebook notebook/Activity2_Synthetic.ipynb
```

Full write-up in `report/Activity2_Synthetic_Report.docx`.
