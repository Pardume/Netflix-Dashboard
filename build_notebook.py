"""Build netflix_analysis.ipynb from analysis.py, split into narrated cells."""
import re
import nbformat as nbf

src = open("analysis.py").read()
# strip module docstring and Agg backend (notebook uses inline)
src = re.sub(r'^""".*?"""\n', "", src, flags=re.S)
src = src.replace('import matplotlib\nmatplotlib.use("Agg")\n', "%matplotlib inline\n")

# split into chunks at section markers
lines = src.splitlines()
chunks, cur = [], []
marker = re.compile(r"^# (-{4,}|={4,}|\d+ )")
for ln in lines:
    if marker.match(ln) and cur:
        chunks.append("\n".join(cur).strip())
        cur = []
    cur.append(ln)
chunks.append("\n".join(cur).strip())

MD = {
    "# ---------------- 1. LOAD": "## 1. Data Cleaning Pipeline\n### 1.1 Load dataset",
    "# ---------------- 2. MISSING": "### 1.2 Missing value handling\n"
        "Strategy per column: `director`/`cast`/`country` are *missing-not-at-random* "
        "(structural absence) → filled with `'Unknown'`; `date_added` (0.18%) → dropped; "
        "`rating` → mode imputation within content type.",
    "# ---------------- 3. DUP": "### 1.3 Duplicates",
    "# ---------------- 4. TYPES": "### 1.4 Type validation & feature engineering",
    "# ---------------- 5. OUTLIERS": "### 1.5 Outlier detection (IQR)\n"
        "Outliers are flagged, not removed — 3-minute shorts and 300-minute epics are real titles.",
    "# ================= EDA": "## 2. Exploratory Data Analysis\nUnivariate → bivariate → multivariate.",
    "# 1 pie": "### 2.1 Content by type (univariate)",
    "# 2 bar": "### 2.2 Top 15 genres (univariate)",
    "# 3 line": "### 2.3 Release year trends (bivariate)",
    "# 4 line": "### 2.4 Platform additions over time",
    "# 5 hist": "### 2.5 Movie duration distribution (univariate)",
    "# 6 bar": "### 2.6 TV show seasons",
    "# 7 scatter": "### 2.7 Rating vs release year (bivariate)",
    "# 8 heatmap": "### 2.8 Genre co-occurrence heatmap (multivariate)",
    "# 9 bar": "### 2.9 Top producing countries",
    "# 10 box": "### 2.10 Duration by maturity rating (box plot)",
    "# 11 count": "### 2.11 Rating distribution by type",
    "# 12 multivariate": "### 2.12 Additions by month × year (multivariate)",
    "# 13 multivariate": "### 2.13 Duration by decade & genre (multivariate)",
    "# 14 content": "### 2.14 Content age when added",
    "# ---------------- stats": "## 3. Summary statistics",
}

nb = nbf.v4.new_notebook()
nb.cells.append(nbf.v4.new_markdown_cell(
    "# Netflix Content Analytics\n"
    "**Data cleaning, EDA, and visualization pipeline** — dataset: `netflix_titles.csv` "
    "(6,234 titles). Companion deliverables: `dashboard.html` (interactive) and "
    "`insight_report.md`.\n\n*Manasv Pareek — July 2026*"))

for ch in chunks:
    first = ch.splitlines()[0]
    for k, v in MD.items():
        if first.startswith(k):
            nb.cells.append(nbf.v4.new_markdown_cell(v))
            break
    # in-notebook: show figures inline too
    code = ch.replace('save(fig, ', 'save(fig, ') # kept saving; add inline display
    nb.cells.append(nbf.v4.new_code_cell(code))

# patch: redefine save() in notebook to also display
for c in nb.cells:
    if c.cell_type == "code" and "def save(fig, name):" in c.source:
        c.source = c.source.replace(
            "    plt.close(fig)\n    print(\"chart:\", name)",
            "    print(\"chart saved:\", name)")
nbf.write(nb, "netflix_analysis.ipynb")
print("cells:", len(nb.cells))
