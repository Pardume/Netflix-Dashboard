"""Netflix Content Analytics — cleaning + EDA + visualizations.

Run from netflix_project/: python3 analysis.py
Outputs: data/netflix_cleaned.csv, charts/*.png, eda_stats.json
"""
import json
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="deep")
RED, DARK = "#E50914", "#221F1F"
PALETTE = sns.color_palette(["#E50914", "#B20710", "#F5F5F1", "#564D4D", "#831010"])

cleaning_log = []


def log(msg):
    cleaning_log.append(msg)
    print("CLEAN:", msg)


# ---------------- 1. LOAD ----------------
df = pd.read_csv("data/netflix_titles.csv")
log(f"Loaded raw dataset: {df.shape[0]} rows x {df.shape[1]} columns")

# ---------------- 2. MISSING VALUES ----------------
miss = df.isna().sum()
log("Missing before: " + ", ".join(f"{k}={v}" for k, v in miss[miss > 0].items()))

# director/cast/country: MNAR (structurally absent, e.g. TV shows rarely list a
# single director). Imputing a mode would fabricate data -> fill 'Unknown'.
for col in ["director", "cast", "country"]:
    df[col] = df[col].fillna("Unknown")
log("director/cast/country: filled with 'Unknown' (categorical, MNAR — mode imputation would fabricate)")

# date_added: only 11 rows (0.18%) -> drop (needed for time-based analysis)
n = df["date_added"].isna().sum()
df = df.dropna(subset=["date_added"])
log(f"date_added: dropped {n} rows (0.18% — negligible loss, column needed for trend analysis)")

# rating: 10 rows -> impute with mode within same type
mode_by_type = df.groupby("type")["rating"].agg(lambda s: s.mode()[0])
mask = df["rating"].isna()
df.loc[mask, "rating"] = df.loc[mask, "type"].map(mode_by_type)
log(f"rating: {mask.sum()} rows imputed with mode of same content type ({dict(mode_by_type)})")

# ---------------- 3. DUPLICATES ----------------
d_id = df.duplicated(subset="show_id").sum()
d_tt = df.duplicated(subset=["title", "type", "release_year"]).sum()
df = df.drop_duplicates(subset=["title", "type", "release_year"])
log(f"Duplicates: {d_id} by show_id, {d_tt} by (title,type,year) — removed {d_tt}")

# ---------------- 4. TYPES / DERIVED ----------------
df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
df["year_added"] = df["date_added"].dt.year
df["month_added"] = df["date_added"].dt.month_name()
df["type"] = df["type"].astype("category")
df["duration_int"] = df["duration"].str.extract(r"(\d+)").astype(int)
df["duration_unit"] = np.where(df["type"] == "Movie", "min", "seasons")
df["main_country"] = df["country"].str.split(",").str[0].str.strip()
df["main_genre"] = df["listed_in"].str.split(",").str[0].str.strip()
df["content_age"] = df["year_added"] - df["release_year"]
log("date_added -> datetime; extracted year_added, month_added, duration_int, main_country, main_genre, content_age")

# ---------------- 5. OUTLIERS (IQR on movie duration) ----------------
mv = df[df["type"] == "Movie"]["duration_int"]
q1, q3 = mv.quantile([0.25, 0.75])
iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
out = mv[(mv < lo) | (mv > hi)]
log(f"Movie duration IQR fences [{lo:.0f}, {hi:.0f}] min -> {len(out)} outliers "
    f"(min {mv.min()}, max {mv.max()}). Kept & flagged: genuine shorts/epics, not errors.")
df["is_duration_outlier"] = False
df.loc[df["type"] == "Movie", "is_duration_outlier"] = (mv < lo) | (mv > hi)

# negative content_age (added before release) = pre-release listings, clip to 0
neg = (df["content_age"] < 0).sum()
df["content_age"] = df["content_age"].clip(lower=0)
log(f"content_age: {neg} negative values (pre-release listings) clipped to 0")

df.to_csv("data/netflix_cleaned.csv", index=False)
log(f"Saved cleaned dataset: {df.shape[0]} rows x {df.shape[1]} columns -> data/netflix_cleaned.csv")

with open("cleaning_log.txt", "w") as f:
    f.write("\n".join(cleaning_log))

# ================= EDA & CHARTS =================
movies = df[df["type"] == "Movie"]
shows = df[df["type"] == "TV Show"]
genres = df["listed_in"].str.split(", ").explode().str.strip()

def save(fig, name):
    fig.savefig(f"charts/{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("chart:", name)

# 1 pie: content by type
fig, ax = plt.subplots(figsize=(7, 7))
tc = df["type"].value_counts()
ax.pie(tc, labels=tc.index, autopct="%1.1f%%", colors=[RED, DARK],
       textprops={"fontsize": 13}, explode=[0.02, 0.02],
       wedgeprops={"edgecolor": "white"})
ax.set_title("Content by Type", fontsize=15, weight="bold")
save(fig, "01_type_pie")

# 2 bar: top 15 genres
fig, ax = plt.subplots(figsize=(10, 7))
g15 = genres.value_counts().head(15)
sns.barplot(x=g15.values, y=g15.index, color=RED, ax=ax)
ax.set_title("Top 15 Genres", fontsize=15, weight="bold")
ax.set_xlabel("Number of titles")
save(fig, "02_top_genres")

# 3 line: release year trends
fig, ax = plt.subplots(figsize=(11, 6))
for t, c in [("Movie", RED), ("TV Show", DARK)]:
    sub = df[df["type"] == t]
    sub[sub["release_year"] >= 1990].groupby("release_year").size().plot(ax=ax, color=c, lw=2.5, label=t)
ax.set_title("Titles by Release Year (1990+)", fontsize=15, weight="bold")
ax.set_ylabel("Titles released")
ax.legend()
save(fig, "03_release_trend")

# 4 line: additions to platform over time
fig, ax = plt.subplots(figsize=(11, 6))
df.groupby(["year_added", "type"]).size().unstack().plot(ax=ax, color=[RED, DARK], lw=2.5, marker="o")
ax.set_title("Content Added to Netflix by Year", fontsize=15, weight="bold")
ax.set_ylabel("Titles added")
save(fig, "04_added_trend")

# 5 hist: movie duration
fig, ax = plt.subplots(figsize=(10, 6))
sns.histplot(movies["duration_int"], bins=40, color=RED, kde=True, ax=ax)
ax.axvline(movies["duration_int"].median(), color=DARK, ls="--", label=f"median {movies['duration_int'].median():.0f} min")
ax.set_title("Movie Duration Distribution", fontsize=15, weight="bold")
ax.set_xlabel("Minutes")
ax.legend()
save(fig, "05_duration_hist")

# 6 bar: TV show seasons
fig, ax = plt.subplots(figsize=(10, 6))
sc = shows["duration_int"].value_counts().sort_index()
sns.barplot(x=sc.index, y=sc.values, color=DARK, ax=ax)
ax.set_title("TV Shows by Number of Seasons", fontsize=15, weight="bold")
ax.set_xlabel("Seasons"); ax.set_ylabel("Shows")
save(fig, "06_seasons_bar")

# 7 scatter: rating vs release year (rating ordered as maturity)
order = ["G", "TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "PG", "TV-PG", "PG-13",
         "TV-14", "R", "NC-17", "TV-MA", "NR", "UR"]
order = [r for r in order if r in df["rating"].unique()]
fig, ax = plt.subplots(figsize=(11, 6))
sub = df[df["release_year"] >= 1980]
sns.stripplot(data=sub, x="release_year", y="rating", order=order, hue="type",
              palette=[RED, DARK], size=2.5, alpha=0.4, ax=ax, jitter=0.3)
ax.xaxis.set_major_locator(plt.MaxNLocator(10))
ax.set_title("Maturity Rating vs Release Year", fontsize=15, weight="bold")
save(fig, "07_rating_vs_year")

# 8 heatmap: genre co-occurrence
top_g = genres.value_counts().head(12).index
gm = pd.DataFrame({g: df["listed_in"].str.contains(g, regex=False) for g in top_g})
co = gm.T.astype(int) @ gm.astype(int)
np.fill_diagonal(co.values, 0)
fig, ax = plt.subplots(figsize=(11, 9))
sns.heatmap(co, annot=True, fmt="d", cmap="Reds", ax=ax, cbar_kws={"label": "co-occurrences"})
ax.set_title("Genre Co-occurrence (Top 12 Genres)", fontsize=15, weight="bold")
save(fig, "08_genre_heatmap")

# 9 bar: top countries
fig, ax = plt.subplots(figsize=(10, 7))
cc = df[df["main_country"] != "Unknown"]["main_country"].value_counts().head(15)
sns.barplot(x=cc.values, y=cc.index, color=RED, ax=ax)
ax.set_title("Top 15 Producing Countries", fontsize=15, weight="bold")
ax.set_xlabel("Number of titles")
save(fig, "09_countries")

# 10 box: ratings distribution (duration by rating)
fig, ax = plt.subplots(figsize=(12, 6))
top_r = df["rating"].value_counts().head(8).index
sns.boxplot(data=movies[movies["rating"].isin(top_r)], x="rating", y="duration_int",
            order=[r for r in order if r in top_r], color=RED, ax=ax)
ax.set_title("Movie Duration by Maturity Rating", fontsize=15, weight="bold")
ax.set_ylabel("Minutes")
save(fig, "10_rating_box")

# 11 count: rating distribution by type
fig, ax = plt.subplots(figsize=(12, 6))
sns.countplot(data=df, x="rating", hue="type", order=df["rating"].value_counts().index,
              palette=[RED, DARK], ax=ax)
ax.set_title("Maturity Rating Distribution by Type", fontsize=15, weight="bold")
plt.xticks(rotation=45)
save(fig, "11_rating_dist")

# 12 multivariate heatmap: additions by month x year
piv = df.pivot_table(index="month_added", columns="year_added", values="show_id", aggfunc="count")
months = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
piv = piv.reindex(months)
fig, ax = plt.subplots(figsize=(11, 7))
sns.heatmap(piv, cmap="Reds", annot=True, fmt=".0f", ax=ax)
ax.set_title("Content Additions: Month x Year", fontsize=15, weight="bold")
save(fig, "12_month_year_heatmap")

# 13 multivariate: duration trend by genre over decades
top5g = movies["main_genre"].value_counts().head(5).index
sub = movies[movies["main_genre"].isin(top5g) & (movies["release_year"] >= 1990)].copy()
sub["decade"] = (sub["release_year"] // 10) * 10
fig, ax = plt.subplots(figsize=(11, 6))
sns.pointplot(data=sub, x="decade", y="duration_int", hue="main_genre", ax=ax, errorbar=None)
ax.set_title("Avg Movie Duration by Decade & Genre", fontsize=15, weight="bold")
ax.set_ylabel("Minutes")
save(fig, "13_duration_genre_decade")

# 14 content age: how old is content when added
fig, ax = plt.subplots(figsize=(10, 6))
sns.histplot(data=df[df["content_age"] <= 30], x="content_age", hue="type",
             bins=31, palette=[RED, DARK], multiple="stack", ax=ax)
ax.set_title("Content Age When Added to Netflix (years)", fontsize=15, weight="bold")
save(fig, "14_content_age")

# ---------------- stats for report/dashboard ----------------
stats = {
    "total": int(len(df)),
    "movies": int(len(movies)),
    "shows": int(len(shows)),
    "countries": int(df[df["main_country"] != "Unknown"]["main_country"].nunique()),
    "genres": int(genres.nunique()),
    "median_movie_min": float(movies["duration_int"].median()),
    "pct_single_season": float((shows["duration_int"] == 1).mean() * 100),
    "top_genre": genres.value_counts().index[0],
    "top_country": cc.index[0],
    "tvma_pct": float((df["rating"] == "TV-MA").mean() * 100),
    "median_content_age_movie": float(movies["content_age"].median()),
    "median_content_age_show": float(shows["content_age"].median()),
    "peak_add_year": int(df["year_added"].value_counts().idxmax()),
    "intl_movies_rank": "Top genre",
}
with open("eda_stats.json", "w") as f:
    json.dump(stats, f, indent=2)
print(json.dumps(stats, indent=2))
