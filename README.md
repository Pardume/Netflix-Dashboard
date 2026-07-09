# Netflix Content Analytics

A full data analysis pipeline and interactive dashboard exploring Netflix's content catalog — cleaning, EDA, and content-strategy insights derived from 6,220 titles.

![Type Split](charts/01_type_pie.png)

## Overview

Netflix's catalog is movie-heavy (68.5%), adult-oriented (TV-MA is the single largest rating), and increasingly international. This project cleans the raw dataset, runs univariate/bivariate/multivariate EDA, and packages the findings into a reproducible pipeline, 14 publication-quality charts, and a filterable interactive dashboard.

**Full write-up:** [`insight_report.md`](insight_report.md)

## Key Insights

1. **Hyper-growth acquisition, movie-first** — content additions grew 26× between 2015 and 2019 (90 → 2,347 titles/year), tilted toward movies.
2. **International is the strategy, not a niche** — International Movies is the single biggest genre; India alone contributes 13% of attributed titles.
3. **One-season economics** — 67.5% of TV shows have exactly one season, favoring wide pilot bets over long-running franchises.
4. **Adult-skewing catalog** — one in three titles is TV-MA; family-friendly content is a comparatively thin 24%.
5. **Shorter, fresher movies** — runtimes fell from 110.8 min (pre-2000) to 96.0 min (2010s); median title arrives within a year of release.

## Tech Stack

- **Python** — pandas, numpy for cleaning and analysis
- **Matplotlib / Seaborn** — static chart generation
- **Plotly.js + vanilla JS** — interactive dashboard (self-contained HTML)
- **Jupyter Notebook** — executed end-to-end analysis walkthrough

## Project Structure

```
netflix-project/
├── README.md
├── requirements.txt
├── insight_report.md          # full write-up: findings + recommendations
├── cleaning_log.txt           # every cleaning decision, logged
├── analysis.py                # cleaning + EDA + chart generation pipeline
├── build_dashboard.py         # builds the interactive dashboard.html
├── build_notebook.py          # generates netflix_analysis.ipynb
├── netflix_analysis.ipynb     # executed notebook (cleaning + full EDA)
├── dashboard.html             # interactive dashboard (open directly in browser)
├── eda_stats.json             # summary statistics extracted from the EDA
├── charts/                    # 14 exported PNG charts
└── data/
    ├── netflix_titles.csv     # raw dataset
    └── netflix_cleaned.csv    # cleaned dataset (6,220 × 20)
```

## How to Run

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/netflix-project.git
cd netflix-project

# 2. Set up environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Run the full pipeline (cleaning + EDA + charts)
python3 analysis.py

# 4. Rebuild the dashboard (optional — already included)
python3 build_dashboard.py
```

Then open `dashboard.html` directly in a browser to explore the interactive version (filters by type, genre, and year range, with live KPIs and drill-down).

## Data Cleaning Summary

| Issue | Extent | Treatment |
|---|---|---|
| Missing `director` | 1,969 (31.6%) | Filled `'Unknown'` (missing-not-at-random) |
| Missing `cast`, `country` | 570 / 476 | Filled `'Unknown'` |
| Missing `date_added` | 11 | Rows dropped |
| Missing `rating` | 10 | Mode-imputed within content type |
| Duplicates | 3 | Removed |
| Outliers | 230 movies outside IQR fences | Flagged, kept (genuine titles) |

Full rationale for every decision is in [`cleaning_log.txt`](cleaning_log.txt) and section 2 of [`insight_report.md`](insight_report.md).

## Data Source

[Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) dataset (catalog snapshot through January 2020), via Kaggle.

## License

MIT
