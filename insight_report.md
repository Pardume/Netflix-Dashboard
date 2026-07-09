# Netflix Content Analytics — Insight Report

**Author:** Manasv Pareek · **Date:** July 2026 · **Dataset:** netflix_titles.csv (6,234 raw → 6,220 cleaned titles, catalog through Jan 2020)

---

## Executive Summary

Netflix's catalog is a movie-heavy (68.5%), adult-oriented (TV-MA is the single largest rating at 32.7%), and increasingly international library. Content acquisition accelerated dramatically — additions grew 26× between 2015 and 2019 (90 → 2,347 titles/year) — and the platform prioritizes fresh content: the median title lands on Netflix within one year of release. International Movies is the largest genre, and while the US still produces 40% of the catalog, India (807 titles) has become the clear #2 producer, signaling a deliberate international expansion strategy. Two structural patterns stand out for content strategy: movies have grown steadily shorter (110.8 min average pre-2000 → 96.0 min for 2010s releases), and 67.5% of TV shows have only one season — Netflix bets wide on new series rather than deep on renewals.

## Data Cleaning Summary

All transformations are documented in `cleaning_log.txt` and reproducible via `analysis.py` / `netflix_analysis.ipynb`.

| Issue | Extent | Treatment | Rationale |
|---|---|---|---|
| Missing `director` | 1,969 (31.6%) | Filled `'Unknown'` | Missing-not-at-random (TV shows rarely credit one director); imputation would fabricate data |
| Missing `cast`, `country` | 570 / 476 | Filled `'Unknown'` | Same MNAR logic |
| Missing `date_added` | 11 (0.18%) | Rows dropped | Negligible loss; column essential for trend analysis |
| Missing `rating` | 10 | Mode imputed within content type | Small count; type-conditional mode preserves distribution |
| Duplicates | 3 on (title, type, year) | Removed | Same title re-listed |
| Type validation | — | `date_added` → datetime; `duration` → integer + unit | Enables temporal and numeric analysis |
| Outliers | 230 movies outside IQR fences [42, 158] min | Flagged, kept | 3-min shorts and 312-min epics are genuine titles, not errors |
| Derived features | — | `year_added`, `month_added`, `main_country`, `main_genre`, `content_age` | Support trend, geography, and freshness analysis |

## EDA Findings

**Content mix (univariate).** 4,262 movies (68.5%) vs 1,958 TV shows (31.5%). Median movie runs 98 minutes; the most common TV show length is a single season.

**Genres.** International Movies, Dramas, and Comedies dominate. The genre co-occurrence heatmap shows the strongest pairing is International Movies × Dramas (1,015 titles), confirming international drama as Netflix's core content archetype. Documentaries pair with almost nothing — they are acquired standalone.

**Release year trends (bivariate).** Catalog is heavily skewed to recent releases — most titles were released after 2015. Platform additions peaked in 2019 (2,347). TV's share of additions fell from 42% (2016) to 34% (2019) as movie acquisition scaled faster.

**Duration patterns.** Movie runtimes cluster tightly at 90–110 min. Average runtime declined from 110.8 min (pre-2000 releases) to 96.0 min (2010s) — consistent with streaming-first viewing habits. Duration varies by genre: dramas run longest, documentaries and family films shortest.

**Ratings.** TV-MA (32.7%) and TV-14 lead; family-friendly ratings total only ~24% of the catalog. Rating-vs-year analysis shows a clear shift toward mature content among recent releases — older catalog titles skew PG/TV-PG, post-2015 titles skew TV-MA.

**Geography (multivariate).** 72 producing countries. US (2,296, 40%), India (807), UK (482), Canada (206), Japan (182). India's catalog is overwhelmingly movies; UK and Japan over-index on TV.

**Freshness.** Median content age at addition is 1 year for both types — Netflix is not a back-catalog archive; it competes on recency.

## Key Insights

1. **Hyper-growth acquisition, movie-first.** 26× growth in annual additions (2015–2019), tilted toward movies.
2. **International is the strategy, not a niche.** The single biggest genre is International Movies; India alone contributes 13% of attributed titles.
3. **One-season economics.** 67.5% of shows have exactly one season — a portfolio of cheap pilots-at-scale rather than long-running franchises.
4. **Adult-skewing catalog.** One in three titles is TV-MA; kids/family content is a comparatively thin 24%.
5. **Shorter, fresher movies.** Runtimes down ~15 min versus pre-2000 releases; median title arrives within a year of release.

## Content Strategy Recommendations

1. **Rebalance TV renewals.** With two-thirds of series ending at season one, retention-driving franchises are scarce; fund season 2+ for the top decile of first-season performers.
2. **Double down on international drama.** The International × Drama pairing is the proven core; extend it to under-represented high-growth markets (Southeast Asia, LATAM) where catalog depth lags.
3. **Fill the family gap.** At ~24% family-friendly, the catalog under-serves household accounts; targeted kids/family acquisition is a defensive play against family-focused competitors.
4. **Optimize for the 96-minute movie.** Completion-friendly runtimes align with observed acquisition patterns; use 90–110 min as the default commissioning envelope.
5. **Maintain freshness SLA.** Median 1-year content age is a competitive asset; monitor it as a KPI when scaling acquisition volume.

## Deliverables Map

- `netflix_analysis.ipynb` — executed notebook: cleaning pipeline + full EDA, 14 inline charts
- `analysis.py` / `cleaning_log.txt` — reproducible pipeline + documented decisions
- `charts/` — 14 publication-quality PNGs
- `dashboard.html` — interactive multi-page dashboard (filters: type, genre, year range; 6 live KPIs; click-to-drill-down)
- `data/netflix_cleaned.csv` — cleaned dataset (6,220 × 20)
