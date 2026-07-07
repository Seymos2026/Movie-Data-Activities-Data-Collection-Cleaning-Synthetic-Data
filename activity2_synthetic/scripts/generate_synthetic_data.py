"""Activity 2 — Synthetic movie data via LLM: generate (raw, with realistic flaws),
validate, clean, and produce aggregates + charts.

The raw dataset simulates a genuine LLM CSV response: mostly good, but with the
kinds of mistakes LLMs actually make (out-of-range values, inconsistent category
labels, duplicates, missing cells, numbers formatted as text). Validation catches
them; cleaning fixes or removes them.
"""
import csv, json, random
import pandas as pd
import numpy as np

random.seed(7)
np.random.seed(7)

GENRES = ["Action","Comedy","Drama","Horror","Sci-Fi","Romance",
          "Thriller","Animation","Documentary","Adventure","Fantasy","Crime"]
COUNTRIES = ["USA","UK","France","Japan","South Korea","Canada","Germany",
             "India","Australia","Spain"]
RATINGS = ["G","PG","PG-13","R","NC-17"]

ADJ = ["Silent","Crimson","Hollow","Broken","Golden","Frozen","Last","Distant",
       "Burning","Quiet","Endless","Hidden","Savage","Velvet","Iron","Pale",
       "Restless","Scarlet","Wandering","Fading","Electric","Midnight","Wild","Lonesome"]
NOUN = ["Horizon","Voyage","Empire","Harbor","Machine","Requiem","Cathedral","Orchard",
        "Circuit","Tide","Lantern","Compass","Meridian","Ashes","Signal","Garden",
        "Vault","Prophecy","Carousel","Foundry","Verdict","Mirage","Anthem","Threshold"]
CONN = ["of the","in the","and the","Beyond the","Under the","Without a"]

def make_title():
    r = random.random()
    if r < 0.4:
        return f"The {random.choice(ADJ)} {random.choice(NOUN)}"
    if r < 0.7:
        return f"{random.choice(NOUN)} {random.choice(CONN)} {random.choice(NOUN)}"
    return f"{random.choice(ADJ)} {random.choice(NOUN)}"

# --- Build 100 "clean" base rows ---
rows = []
used = set()
for i in range(1, 101):
    t = make_title()
    while t in used:
        t = make_title()
    used.add(t)
    year = random.randint(1980, 2026)
    rating = round(min(9.6, max(2.2, np.random.normal(6.4, 1.3))), 1)
    runtime = int(min(240, max(60, np.random.normal(112, 22))))
    votes = int(abs(np.random.lognormal(9.5, 1.4))) + 200
    budget = round(abs(np.random.normal(45, 40)) + 1, 1)
    revenue = round(budget * abs(np.random.normal(2.1, 1.4)), 1)
    rows.append({
        "movie_id": f"M{i:03d}",
        "title": t,
        "release_year": str(year),
        "genre": random.choice(GENRES),
        "runtime_minutes": str(runtime),
        "country": random.choice(COUNTRIES),
        "average_rating": f"{rating:.1f}",
        "num_votes": str(votes),
        "budget_million": f"{budget:.1f}",
        "revenue_million": f"{revenue:.1f}",
        "content_rating": random.choice(RATINGS),
    })

# --- Inject realistic LLM flaws (record them for the report) ---
flaws = []
def flaw(desc): flaws.append(desc)

# 1. rating above valid range
rows[7]["average_rating"] = "10.4";  flaw("Row 8 (M008): average_rating 10.4 exceeds the 1.0–10.0 range.")
# 2. rating below valid range
rows[22]["average_rating"] = "0.5";  flaw("Row 23 (M023): average_rating 0.5 is below the 1.0 minimum.")
# 3. inconsistent genre labels for the same category
rows[3]["genre"] = "Sci-Fi";  rows[11]["genre"] = "SciFi";  rows[40]["genre"] = "Science Fiction"
flaw("Rows 12 & 41: genre written as 'SciFi' and 'Science Fiction' instead of the agreed 'Sci-Fi'.")
rows[55]["genre"] = "comedy";  flaw("Row 56 (M056): genre 'comedy' in lowercase — inconsistent casing.")
# 4. duplicate movie_id
rows[60]["movie_id"] = "M015";  flaw("Row 61: movie_id 'M015' duplicates row 15 — IDs must be unique.")
# 5. duplicate title
rows[69]["title"] = rows[9]["title"];  flaw(f"Row 70: title '{rows[9]['title']}' duplicates row 10.")
# 6. missing values
rows[30]["country"] = "";  flaw("Row 31 (M031): country is empty (missing value).")
rows[80]["average_rating"] = "";  flaw("Row 81 (M081): average_rating is empty (missing value).")
rows[80]["revenue_million"] = "";  flaw("Row 81 (M081): revenue_million is empty (missing value).")
# 7. release_year out of range
rows[15]["release_year"] = "2028";  flaw("Row 16 (M016): release_year 2028 is beyond the 2026 maximum.")
rows[88]["release_year"] = "1975";  flaw("Row 89 (M089): release_year 1975 is before the 1980 minimum.")
# 8. numbers formatted as text
rows[5]["num_votes"] = "12,500";  flaw("Row 6 (M006): num_votes '12,500' contains a comma (text, not a number).")
rows[95]["num_votes"] = "N/A";  flaw("Row 96 (M096): num_votes 'N/A' is non-numeric.")
rows[12]["runtime_minutes"] = "120 min";  flaw("Row 13 (M013): runtime_minutes '120 min' has a unit suffix (text).")
# 9. negative / unrealistic
rows[48]["budget_million"] = "-5";  flaw("Row 49 (M049): budget_million -5 is negative.")
rows[33]["runtime_minutes"] = "320";  flaw("Row 34 (M034): runtime_minutes 320 exceeds the 60–240 range.")

COLS = list(rows[0].keys())
with open("movies_synthetic_raw.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("raw written:", len(rows), "rows;", len(flaws), "injected flaws")

# ================= VALIDATION =================
raw = pd.read_csv("movies_synthetic_raw.csv", dtype=str)
issues = {}

# schema
required = ["movie_id","title","release_year","genre","runtime_minutes","country",
            "average_rating","num_votes","budget_million","revenue_million","content_rating"]
issues["missing_columns"] = [c for c in required if c not in raw.columns]
issues["row_count"] = int(len(raw))

# numeric coercion check (which cells are non-numeric)
def bad_numeric(col):
    return raw[raw[col].notna() & pd.to_numeric(raw[col], errors="coerce").isna()][["movie_id", col]].values.tolist()
issues["nonnumeric_num_votes"] = bad_numeric("num_votes")
issues["nonnumeric_runtime"] = bad_numeric("runtime_minutes")

# numeric views for range checks
def num(col): return pd.to_numeric(raw[col], errors="coerce")
yr, rt, ar, nv, bd, rv = num("release_year"), num("runtime_minutes"), num("average_rating"), num("num_votes"), num("budget_million"), num("revenue_million")

issues["missing_cells"] = {c:int(raw[c].isna().sum() + (raw[c]=="").sum()) for c in required}
issues["year_out_of_range"] = raw.loc[(yr<1980)|(yr>2026), "movie_id"].dropna().tolist()
issues["rating_out_of_range"] = raw.loc[(ar<1.0)|(ar>10.0), "movie_id"].dropna().tolist()
issues["runtime_out_of_range"] = raw.loc[(rt<60)|(rt>240), "movie_id"].dropna().tolist()
issues["negative_budget"] = raw.loc[bd<0, "movie_id"].dropna().tolist()
issues["negative_revenue"] = raw.loc[rv<0, "movie_id"].dropna().tolist()
issues["duplicate_ids"] = raw.loc[raw["movie_id"].duplicated(keep=False), "movie_id"].tolist()
issues["duplicate_titles"] = raw.loc[raw["title"].duplicated(keep=False), "title"].tolist()
allowed = set(g.lower() for g in GENRES)
issues["invalid_genres"] = sorted(set(raw.loc[~raw["genre"].str.lower().isin(allowed), "genre"].dropna()))
issues["injected_flaws"] = flaws
total = (len(issues["year_out_of_range"])+len(issues["rating_out_of_range"])+len(issues["runtime_out_of_range"])
         +len(issues["negative_budget"])+len(issues["negative_revenue"])
         +len(set(issues["duplicate_ids"]))+len(issues["invalid_genres"])
         +len(issues["nonnumeric_num_votes"])+len(issues["nonnumeric_runtime"])
         +sum(1 for v in issues["missing_cells"].values() if v>0))
issues["total_issue_categories_triggered"] = int(total)
json.dump(issues, open("a2_validation.json","w"), indent=1)
print("validation done; categories with issues:", total)

# ================= CLEANING =================
df = raw.copy()
log = []

# a) fix numbers-as-text: strip commas and unit suffixes, coerce
df["num_votes"] = df["num_votes"].str.replace(",", "", regex=False)
df["runtime_minutes"] = df["runtime_minutes"].str.replace(r"[^0-9.]", "", regex=True)
for c in ["release_year","runtime_minutes","average_rating","num_votes","budget_million","revenue_million"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
log.append("Stripped commas from num_votes and unit text from runtime_minutes; coerced 6 columns to numeric.")

# b) standardise genre labels
gmap = {"scifi":"Sci-Fi","sci-fi":"Sci-Fi","science fiction":"Sci-Fi"}
df["genre"] = df["genre"].str.strip()
df["genre"] = df["genre"].apply(lambda g: gmap.get(str(g).lower(), str(g).title() if pd.notna(g) else g))
df["genre"] = df["genre"].replace({"Sci-Fi":"Sci-Fi"})
log.append("Standardised genre labels (SciFi / Science Fiction / comedy -> canonical list values).")

n0 = len(df)
# c) drop duplicate movie_ids (keep first)
df = df.drop_duplicates(subset="movie_id", keep="first")
log.append(f"Removed {n0-len(df)} duplicate movie_id row(s).")

# d) drop rows violating hard constraints
before = len(df)
df = df[(df["release_year"]>=1980)&(df["release_year"]<=2026)]
df = df[(df["average_rating"]>=1.0)&(df["average_rating"]<=10.0)]
df = df[(df["runtime_minutes"]>=60)&(df["runtime_minutes"]<=240)]
df = df[(df["budget_million"]>=0)&(df["revenue_million"]>=0)]
log.append(f"Dropped {before-len(df)} row(s) with out-of-range year/rating/runtime or negative budget/revenue.")

# e) drop rows with any remaining missing required value
before = len(df)
df = df.dropna(subset=required)
log.append(f"Dropped {before-len(df)} row(s) with missing required values.")

# derived: decade
df["decade"] = (df["release_year"]//10*10).astype(int)
df["release_year"] = df["release_year"].astype(int)
df["runtime_minutes"] = df["runtime_minutes"].astype(int)
df["num_votes"] = df["num_votes"].astype(int)

df.to_csv("movies_synthetic_clean.csv", index=False)
print("clean written:", df.shape)

# ================= AGGREGATES for dashboard =================
agg = {}
agg["raw_rows"] = int(len(raw))
agg["clean_rows"] = int(len(df))
agg["removed"] = int(len(raw) - len(df))
agg["schema"] = [
    ["movie_id","string","unique ID like M001","no missing"],
    ["title","string","fictional title","no missing"],
    ["release_year","integer","1980–2026","no missing"],
    ["genre","category","one of 12 genres","no missing"],
    ["runtime_minutes","integer","60–240","no missing"],
    ["country","category","production country","no missing"],
    ["average_rating","float","1.0–10.0","no missing"],
    ["num_votes","integer","positive","no missing"],
    ["budget_million","float","≥ 0","no missing"],
    ["revenue_million","float","≥ 0","no missing"],
    ["content_rating","category","G/PG/PG-13/R/NC-17","no missing"],
]
agg["prompt"] = ("Create a synthetic dataset of 100 fictional movies in CSV format.\n"
  "Include the columns: movie_id, title, release_year, genre, runtime_minutes, country, "
  "average_rating, num_votes, budget_million, revenue_million, and content_rating.\n"
  "Use only fictional movie titles. Use release years between 1980 and 2026. "
  "Use runtime values between 60 and 240 minutes. Use average ratings between 1.0 and 10.0. "
  "Use realistic but fictional values. Do not include explanations. Return only the CSV table.")
agg["validation"] = issues
agg["cleaning_log"] = log
agg["genres_allowed"] = GENRES
# raw sample (first 12) for display
agg["raw_sample"] = raw.head(12).fillna("").to_dict(orient="records")
agg["clean_sample"] = df.head(12).astype(object).to_dict(orient="records")
agg["cols"] = required
# distributions on CLEAN data
gc = df["genre"].value_counts()
agg["genre_counts"] = [{"genre":k,"n":int(v)} for k,v in gc.items()]
rc, re_ = np.histogram(df["average_rating"], bins=np.arange(1,10.5,0.5))
agg["rating_hist"] = {"labels":[f"{re_[i]:.1f}" for i in range(len(rc))],"counts":[int(x) for x in rc]}
tc, te = np.histogram(df["runtime_minutes"], bins=np.arange(60,255,15))
agg["runtime_hist"] = {"labels":[f"{int(te[i])}" for i in range(len(tc))],"counts":[int(x) for x in tc]}
dec = df["decade"].value_counts().sort_index()
agg["decade"] = [{"decade":int(k),"n":int(v)} for k,v in dec.items()]
agg["scatter_budget_rev"] = [{"x":float(b),"y":float(r)} for b,r in zip(df["budget_million"], df["revenue_million"])]
agg["scatter_votes_rating"] = [{"x":int(v),"y":float(r)} for v,r in zip(df["num_votes"], df["average_rating"])]
agg["stats"] = {
    "rating_mean": round(float(df["average_rating"].mean()),2),
    "runtime_mean": round(float(df["runtime_minutes"].mean()),1),
    "budget_mean": round(float(df["budget_million"].mean()),1),
    "revenue_mean": round(float(df["revenue_million"].mean()),1),
    "corr_budget_rev": round(float(df["budget_million"].corr(df["revenue_million"])),2),
}
json.dump(agg, open("a2_data.json","w"))
print("aggregates written. clean rows:", agg["clean_rows"], "removed:", agg["removed"])
print("issue flaws:", len(flaws))
