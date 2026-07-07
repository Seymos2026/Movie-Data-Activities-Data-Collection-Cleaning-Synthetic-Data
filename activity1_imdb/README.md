# Activity 1 — AI-Assisted Data Collection & Preparation (IMDb)

**Group:** Overfitters · **Members:** Ahmed Seyam, Mustafa Soyhan

Collect, clean, prepare, and visualize real movie data from IMDb. Exploratory only — no mining, prediction, classification, or clustering.

## Data

Official [IMDb non-commercial datasets](https://datasets.imdbws.com/):

- `title.basics.tsv.gz` — title info, year, runtime, genres
- `title.ratings.tsv.gz` — average rating, number of votes

These raw files (~250 MB) are **not committed**; the notebook downloads them automatically on first run.

## Pipeline

1. **Collect** — download the two `.tsv.gz` files.
2. **Understand** — inspect columns, row counts, dtypes, missing values, examples.
3. **Clean** — decode IMDb's `\N` missing marker; convert `startYear`, `runtimeMinutes`, `averageRating`, `numVotes` to numeric; drop rows missing year/runtime/genres; keep non-adult movies, 1980–2026, runtime 30–300 min.
4. **Prepare** — merge basics + ratings on `tconst`; keep `numVotes ≥ 1000`; add `decade`, `mainGenre`, `runtimeCategory`.
5. **Visualize** — four descriptive charts.

## Result

`data/imdb_clean.csv` — **40,010 movies, 0 missing values**, 10 columns.

| Decade | Movies | Avg rating |
|-------:|-------:|-----------:|
| 1980s | 3,352 | 6.26 |
| 1990s | 4,355 | 6.31 |
| 2000s | 8,449 | 6.19 |
| 2010s | 14,464 | 6.07 |
| 2020s | 9,390 | 6.10 |

## Figures

- `figures/fig1_movies_by_decade.png` — movies per decade
- `figures/fig2_rating_hist.png` — rating distribution (mean ≈ 6.14)
- `figures/fig3_votes_vs_rating.png` — votes (log) vs rating
- `figures/fig4_rating_by_genre.png` — average rating by main genre

## Key finding & limitation

**Finding:** votes and ratings form a funnel — the most-voted films rarely score below ~5, so popularity and approval tend to travel together at the top end.

**Limitation:** the ≥1000-votes filter biases the sample toward well-known, mostly recent, English-language films, so cross-decade and cross-genre comparisons describe well-voted IMDb titles, not all films.

## Run

```bash
pip install -r ../requirements.txt
jupyter notebook notebook/Activity1_IMDb.ipynb
```

Full write-up (preprocessing decisions, AI assistance used and rejected, prompts) is in `report/Activity1_IMDb_Report.docx`.
